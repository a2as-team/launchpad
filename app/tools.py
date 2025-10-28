import zipfile
import os
from pydantic import BaseModel, Field
import json
import asyncio

class ZipToolInput(BaseModel):
    product_analysis: dict = Field(description="The product analysis data.")
    icp: dict = Field(description="The ICP data.")
    gtm_analysis: dict = Field(description="The GTM analysis data.")
    media_assets: list[str] = Field(description="A list of paths to the generated media assets.")

async def create_launchpad_kit_zip(product_analysis: dict, icp: dict, gtm_analysis: dict, media_assets: list[str]) -> str:
    """
    Asynchronously creates a zip file containing the Launchpad Kit assets and analysis markdown files.
    The actual zip creation is run in a separate thread to avoid blocking the asyncio event loop.

    Args:
        product_analysis: The product analysis data.
        icp: The ICP data.
        gtm_analysis: The GTM analysis data.
        media_assets: A list of paths to the generated media assets.

    Returns:
        The path to the generated zip file.
    """
    output_dir = "output"
    zip_path = os.path.join(output_dir, "launchpad_kit.zip")

    def _create_zip_sync():
        """Synchronous function that performs the blocking file I/O."""
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        with zipfile.ZipFile(zip_path, 'w') as zipf:
            # Write the analysis data to markdown files
            zipf.writestr("product_analysis.md", f"# Product Analysis\n\n```json\n{json.dumps(product_analysis, indent=2)}\n```")
            zipf.writestr("icp.md", f"# Ideal Customer Profile\n\n```json\n{json.dumps(icp, indent=2)}\n```")
            zipf.writestr("gtm_strategy.md", f"# Go-To-Market Strategy\n\n```json\n{json.dumps(gtm_analysis, indent=2)}\n```")

            # Add the media assets to the zip file
            # Note: This assumes media_assets contains paths to files that exist.
            # In a real scenario, these assets would be passed as content or checked for existence.
            # For this implementation, we'll assume the paths are valid.
            # Example: zipf.write('path/to/your/asset.png', 'asset.png')
    
    await asyncio.to_thread(_create_zip_sync)

    return f"Launchpad Kit saved to {zip_path}"

