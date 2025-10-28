from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
from fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()

mcp = FastMCP("NanoBananaImageGenerator")

@mcp.tool()
def generate__image(prompt: str) -> str:
    """Generates an image based on a prompt using Nano Banana 

    Args:
        prompt: The text prompt to generate the image from.

    Returns:
        The GCS URL of the uploaded image.
    """


    client = genai.Client()

    generate_content_config = types.GenerateContentConfig(
        temperature=1,
        top_p=0.95,
        max_output_tokens=32768,
        response_modalities=["IMAGE"],
        image_config=types.ImageConfig(
            aspect_ratio="9:16",
        ),
        candidate_count=1,
        safety_settings=[
            types.SafetySetting(
                category="HARM_CATEGORY_HATE_SPEECH",
                threshold="OFF"
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_DANGEROUS_CONTENT",
                threshold="OFF"
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_SEXUALLY_EXPLICIT",
                threshold="OFF"
            ),
            types.SafetySetting(
                category="HARM_CATEGORY_HARASSMENT",
                threshold="OFF"
            )
        ],
    )

    response = client.models.generate_content(
        model="gemini-2.5-flash-image",
        contents=[prompt],
        config=generate_content_config
    )

    image_name = ""
    for part in response.candidates[0].content.parts:
        if part.text is not None:
            print(part.text)
        elif part.inline_data is not None:
            image = Image.open(BytesIO(part.inline_data.data))
            image.save("generated_image.png")
            image_name = "generated_image.png"

    return image_name


if __name__ == "__main__":
    mcp.run(transport="http", port=3001)