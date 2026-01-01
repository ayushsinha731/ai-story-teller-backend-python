"""Story service for story management and operations."""
from typing import List, Optional
from bson import ObjectId
from cloudinary import uploader as cloudinary_uploader
from cloudinary import config as cloudinary_config
from app.schemas.story import Story, PageContent
from app.schemas.assignment import Assignment
from app.schemas.feedback import Feedback
from app.models.story import CreateStoryRequest
from app.openai_client.story_generator import generate_story
from app.openai_client.image_generator import generate_image
from app.openai_client.question_generator import generate_questions
from app.openai_client.feedback_generator import generate_feedback
from app.services.rag_service import rag_service
from app.exceptions import NotFoundError, ForbiddenError
from app.config import settings
from app.utils.logger import logger
import asyncio

# Configure Cloudinary
cloudinary_config(
    cloud_name=settings.cloudinary_cloud_name,
    api_key=settings.cloudinary_api_key,
    api_secret=settings.cloudinary_api_secret
)


class StoryService:
    """Service for story-related operations."""
    
    @staticmethod
    async def create_story(
        story_data: CreateStoryRequest,
        user_id: ObjectId,
        author_name: str
    ) -> Story:
        """
        Create a new story with RAG-enhanced generation.
        
        Args:
            story_data: Story creation data
            user_id: ID of user creating the story
            author_name: Name of the author
            
        Returns:
            Created story document
        """
        try:
            # Generate story using OpenAI with RAG
            generated_story = await generate_story(
                story_description=story_data.story_description,
                story_title=story_data.story_title,
                max_pages=story_data.max_pages,
                child_age=story_data.child_age,
                use_rag=True
            )
            
            # Process story content and images
            story_contents = []
            page_texts = generated_story.get("storyContent", [])
            
            # Generate images if requested (parallelize where possible)
            image_tasks = []
            if story_data.include_image:
                for i, page_data in enumerate(page_texts):
                    page_text = page_data.get("pageText", "")
                    # Generate images for pages 0, 2, 4, etc. (every other page)
                    if i % 3 == 0 or i % 3 == 2:
                        image_tasks.append((i, generate_image(page_text)))
            
            # Execute image generation in parallel
            image_results = {}
            if image_tasks:
                image_coroutines = [task[1] for task in image_tasks]
                image_urls = await asyncio.gather(*image_coroutines, return_exceptions=True)
                for (idx, _), url in zip(image_tasks, image_urls):
                    if not isinstance(url, Exception) and url:
                        image_results[idx] = url
            
            # Build story content with images
            for i, page_data in enumerate(page_texts):
                page_text = page_data.get("pageText", "")
                page_image = None
                
                if i in image_results:
                    image_url = image_results[i]
                    # Upload to Cloudinary
                    try:
                        uploaded = cloudinary_uploader.upload(image_url)
                        page_image = uploaded.get("secure_url")
                    except Exception as e:
                        logger.warning(f"Failed to upload image to Cloudinary: {e}")
                        page_image = image_url  # Use original URL as fallback
                
                story_contents.append(PageContent(
                    page_text=page_text,
                    page_image=page_image
                ))
            
            # Create story document
            story = Story(
                story_title=story_data.story_title,
                story_description=story_data.story_description,
                story_content=story_contents,
                story_author=author_name,
                created_by=user_id,
                max_pages=story_data.max_pages
            )
            await story.insert()
            
            # Index story in ChromaDB for RAG
            try:
                story_content_text = " ".join([page.page_text for page in story_contents])
                await rag_service.add_story_to_index(
                    story_id=str(story.id),
                    story_title=story.story_title,
                    story_description=story.story_description,
                    story_content=story_content_text,
                    child_age=story_data.child_age,
                    metadata={"user_id": str(user_id), "author": author_name}
                )
            except Exception as e:
                logger.warning(f"Failed to index story in ChromaDB: {e}")
            
            logger.info(f"Story created: {story.id}")
            return story
            
        except Exception as e:
            logger.error(f"Error creating story: {e}")
            raise Exception(f"Failed to create story: {str(e)}")
    
    @staticmethod
    async def get_story(story_id: str, user_id: ObjectId) -> Story:
        """
        Get a story by ID with ownership validation.
        
        Args:
            story_id: Story ID
            user_id: User ID for ownership check
            
        Returns:
            Story document
        """
        try:
            story = await Story.get(story_id)
            if not story:
                raise NotFoundError("Story not found")
            
            if story.created_by != user_id:
                raise ForbiddenError("Unauthorized access to this story")
            
            return story
        except (NotFoundError, ForbiddenError):
            raise
        except Exception as e:
            logger.error(f"Error getting story: {e}")
            raise Exception(f"Failed to get story: {str(e)}")
    
    @staticmethod
    async def get_all_stories(
        user_id: ObjectId,
        page: int = 1,
        limit: int = 10
    ) -> tuple[List[Story], int]:
        """
        Get all stories for a user with pagination.
        
        Args:
            user_id: User ID
            page: Page number (1-based)
            limit: Items per page
            
        Returns:
            Tuple of (stories list, total count)
        """
        try:
            skip = (page - 1) * limit
            stories = await Story.find(
                Story.created_by == user_id
            ).sort(-Story.created_at).skip(skip).limit(limit).to_list()
            
            total = await Story.find(Story.created_by == user_id).count()
            
            return stories, total
        except Exception as e:
            logger.error(f"Error getting all stories: {e}")
            raise Exception(f"Failed to get stories: {str(e)}")
    
    @staticmethod
    async def create_assignment(story_id: str, user_id: ObjectId) -> Assignment:
        """
        Create or get existing assignment for a story.
        
        Args:
            story_id: Story ID
            user_id: User ID
            
        Returns:
            Assignment document
        """
        try:
            # Check if assignment already exists
            existing = await Assignment.find_one(
                Assignment.sid == ObjectId(story_id),
                Assignment.uid == user_id
            )
            if existing:
                return existing
            
            # Get story
            story = await Story.get(story_id)
            if not story:
                raise NotFoundError("Story not found")
            
            # Generate questions
            story_content_dict = [
                {"pageText": page.page_text}
                for page in story.story_content
            ]
            questions_data = await generate_questions(story_content_dict, story.story_title)
            
            # Create assignment
            assignment = Assignment(
                sid=ObjectId(story_id),
                uid=user_id,
                questions=questions_data.get("questions", [])
            )
            await assignment.insert()
            
            logger.info(f"Assignment created: {assignment.id}")
            return assignment
            
        except (NotFoundError, Exception) as e:
            if isinstance(e, NotFoundError):
                raise
            logger.error(f"Error creating assignment: {e}")
            raise Exception(f"Failed to create assignment: {str(e)}")
    
    @staticmethod
    async def generate_feedback_for_assignment(
        story_id: str,
        user_id: ObjectId,
        answers: List[str]
    ) -> Feedback:
        """
        Generate feedback for user answers.
        
        Args:
            story_id: Story ID
            user_id: User ID
            answers: List of user answers
            
        Returns:
            Feedback document
        """
        try:
            # Get assignment
            assignment = await Assignment.find_one(
                Assignment.sid == ObjectId(story_id),
                Assignment.uid == user_id
            )
            if not assignment:
                raise NotFoundError("Assignment not found")
            
            # Get story
            story = await Story.get(story_id)
            if not story:
                raise NotFoundError("Story not found")
            
            # Add user answers to questions
            questions_with_answers = assignment.questions.copy()
            for i, answer in enumerate(answers):
                if i < len(questions_with_answers):
                    questions_with_answers[i].user_answer = answer
            
            # Convert to dict format for feedback generator
            questions_dict = [
                {
                    "question": q.question,
                    "answer": q.answer,
                    "userAnswer": q.user_answer or ""
                }
                for q in questions_with_answers
            ]
            
            story_content_dict = [
                {"pageText": page.page_text}
                for page in story.story_content
            ]
            
            # Generate feedback
            feedback_data = await generate_feedback(questions_dict, story_content_dict)
            
            # Create feedback document
            feedback = Feedback(
                sid=ObjectId(story_id),
                uid=user_id,
                feedbacks=feedback_data.get("results", [])
            )
            await feedback.insert()
            
            logger.info(f"Feedback generated: {feedback.id}")
            return feedback
            
        except (NotFoundError, Exception) as e:
            if isinstance(e, NotFoundError):
                raise
            logger.error(f"Error generating feedback: {e}")
            raise Exception(f"Failed to generate feedback: {str(e)}")
    
    @staticmethod
    async def get_feedback(story_id: str, user_id: ObjectId) -> Feedback:
        """
        Get feedback for a story.
        
        Args:
            story_id: Story ID
            user_id: User ID
            
        Returns:
            Feedback document
        """
        try:
            feedback = await Feedback.find_one(
                Feedback.sid == ObjectId(story_id),
                Feedback.uid == user_id
            )
            if not feedback:
                raise NotFoundError("Feedback not found")
            return feedback
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting feedback: {e}")
            raise Exception(f"Failed to get feedback: {str(e)}")


story_service = StoryService()

