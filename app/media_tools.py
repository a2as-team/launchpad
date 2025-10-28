from google.adk import Agent
from google.adk.tools import load_artifacts
from google.adk.tools.tool_context import ToolContext
from google.genai import Client
from google.genai import types

from PIL import Image
from io import BytesIO
import base64

def generate_image(prompt: str, tool_context: 'ToolContext'):
    """Generates an image based on a prompt using Nano Banana and returns the image name.

    Args:
        prompt: The text prompt to generate the image from.

    Returns:
        A dictionary containing the status, detail, and filename of the generated image.
    """


    client = Client()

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

    # response = asyncio.to_thread(
    #     client.models.generate_content,
    #     model="gemini-2.5-flash-image",
    #     contents=[prompt],
    #     config=generate_content_config
    # )

    response =  client.models.generate_content(
        model="gemini-2.5-flash-image",
        contents=[prompt],
        config=generate_content_config
    )

    image_name = ""
    image_b64 = ""
    for part in response.candidates[0].content.parts:
        if part.text is not None:
            print(part.text)
        elif part.inline_data is not None:
            image_bytes = part.inline_data.data
            image = Image.open(BytesIO(image_bytes))
            image.save("generated_image.png")
            image_name = "generated_image.png"
            image_b64 = base64.b64encode(image_bytes).decode("utf-8")

    # await tool_context.save_artifact(
    #   'image.png',
    #   types.Part.from_bytes(data=image_b64, mime_type='image/png'),
    # )
    return {
        'status': 'success',
        'detail': 'Image generated successfully and stored in artifacts.',
        'filename': 'generated_image.png',
    }
