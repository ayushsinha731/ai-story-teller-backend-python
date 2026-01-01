"""Image generation using OpenAI DALL-E."""
from openai import AsyncOpenAI
from app.config import settings
from app.utils.logger import logger

client = AsyncOpenAI(api_key=settings.openai_api_key)


async def generate_image(page_text: str) -> str | None:
    """
    Generate image for story page using OpenAI DALL-E.
    
    Args:
        page_text: Text content of the page
        
    Returns:
        Image URL or None if generation fails
    """
    try:
        # Create system prompt for image prompt generation
        system_prompt = """You are an AI assistant designed to generate images for children's stories. Focus on extracting key points from long text and use these to generate simple, child-friendly, imaginative images. Ensure images align with the age group and story's tone."""
        
        # Create user prompt to extract visual elements
        user_prompt = f"""Extract key visual elements not more than 30 words or two short sentences from this story content: {page_text}. Focus on the most important details in sequence. Ensure the image is vivid, imaginative, and age-appropriate, capturing the key scene and emotions."""
        
        # Get image prompt from GPT
        chat_response = await client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )
        
        final_prompt = chat_response.choices[0].message.content.replace("\n", " ")
        
        # Generate image
        image_response = await client.images.generate(
            model="dall-e-3",
            prompt=final_prompt,
            n=1,
            size="1024x1024",
            quality="standard",
            style="vivid"
        )
        
        if image_response.data and len(image_response.data) > 0:
            image_url = image_response.data[0].url
            logger.info("Image generated successfully")
            return image_url
        else:
            logger.error("No image URL returned in response")
            return None
            
    except Exception as e:
        logger.error(f"Error generating image: {e}")
        return None

