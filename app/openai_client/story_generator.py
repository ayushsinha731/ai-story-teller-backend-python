"""Story generation with RAG enhancement."""
import json
from openai import AsyncOpenAI
from typing import Dict, List, Optional
from app.config import settings
from app.services.rag_service import rag_service
from app.utils.logger import logger
from langchain_core.documents import Document


client = AsyncOpenAI(api_key=settings.openai_api_key)


async def generate_story(
    story_description: str,
    story_title: str,
    max_pages: int,
    child_age: int,
    use_rag: bool = True
) -> Dict:
    """
    Generate story using OpenAI with optional RAG enhancement.
    
    Args:
        story_description: Description of the story
        story_title: Title of the story
        max_pages: Maximum number of pages
        child_age: Child's age for age-appropriate content
        use_rag: Whether to use RAG for context enhancement
        
    Returns:
        Generated story dictionary
    """
    try:
        # Retrieve similar stories using RAG
        similar_stories_context = ""
        educational_context = ""
        
        if use_rag:
            try:
                # Retrieve similar stories
                query = f"{story_title} {story_description}"
                similar_stories = await rag_service.retrieve_similar_stories(
                    query=query,
                    child_age=child_age,
                    top_k=2
                )
                
                if similar_stories:
                    similar_stories_context = "\n\n".join([
                        f"Example Story {i+1}:\n{doc.page_content[:500]}..."
                        for i, doc in enumerate(similar_stories)
                    ])
                
                # Retrieve educational context (optional)
                educational_docs = await rag_service.retrieve_educational_context(
                    topic=story_description,
                    age_group=child_age,
                    top_k=1
                )
                
                if educational_docs:
                    educational_context = "\n\n".join([
                        doc.page_content for doc in educational_docs
                    ])
                    
            except Exception as e:
                logger.warning(f"RAG retrieval failed, continuing without RAG: {e}")
        
        # Build enhanced system prompt
        system_prompt = """You are a helpful and creative assistant designed to generate engaging and age-appropriate stories for children. Your stories should be fun, imaginative, and suitable for the given age group, ensuring they are both entertaining and educational."""
        
        if educational_context:
            system_prompt += f"\n\nEducational Guidelines:\n{educational_context}"
        
        if similar_stories_context:
            system_prompt += f"\n\nExample Similar Stories (for style reference, create something unique):\n{similar_stories_context}"
        
        # Build user prompt
        user_prompt = f"""Generate a story for a child of age {child_age} with the following details:
        - Story Title: "{story_title}"
        - Story Description: "{story_description}"
        - The story should contain a maximum of {max_pages} pages.
        - Each page should have a "pageText" field containing a portion of the story.
        - Each page should have a minimum of 250 words.
        - The response should follow this format:
        
        {{
          "storyTitle": "{story_title}",
          "storyDescription": "{story_description}",
          "storyContent": [
            {{
              "pageText": "Text for page 1"
            }},
            {{
              "pageText": "Text for page 2"
            }}
          ]
        }}
        
        Ensure that the story is age-appropriate for a child of age {child_age}.
        Create an original and unique story."""
        
        # Generate story
        response = await client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.8
        )
        
        story_content = response.choices[0].message.content
        
        # Parse JSON response
        try:
            # Try to extract JSON from markdown code blocks if present
            if "```json" in story_content:
                story_content = story_content.split("```json")[1].split("```")[0].strip()
            elif "```" in story_content:
                story_content = story_content.split("```")[1].split("```")[0].strip()
            
            return json.loads(story_content)
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse error: {e}")
            logger.error(f"Response content: {story_content[:500]}")
            # Return as plain text if JSON parsing fails
            return {
                "storyTitle": story_title,
                "storyDescription": story_description,
                "storyContent": [{"pageText": story_content}]
            }
            
    except Exception as e:
        logger.error(f"Error generating story: {e}")
        raise Exception(f"Failed to generate story: {str(e)}")

