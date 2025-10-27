import zipfile
import os
from pydantic import BaseModel, Field
import json

class ZipToolInput(BaseModel):
    product_analysis: dict = Field(description="The product analysis data.")
    icp: dict = Field(description="The ICP data.")
    gtm_analysis: dict = Field(description="The GTM analysis data.")
    media_assets: list[str] = Field(description="A list of paths to the generated media assets.")

def create_launchpad_kit_zip(product_analysis: dict, icp: dict, gtm_analysis: dict, media_assets: list[str]) -> str:
    """
    Creates a zip file containing the Launchpad Kit assets and analysis markdown files.

    Args:
        product_analysis: The product analysis data.
        icp: The ICP data.
        gtm_analysis: The GTM analysis data.
        media_assets: A list of paths to the generated media assets.

    Returns:
        The path to the generated zip file.
    """
    output_dir = "output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    zip_path = os.path.join(output_dir, "launchpad_kit.zip")

    with zipfile.ZipFile(zip_path, 'w') as zipf:
        # Write the analysis data to markdown files
        zipf.writestr("product_analysis.md", f"# Product Analysis\n\n```json\n{json.dumps(product_analysis, indent=2)}\n```")
        zipf.writestr("icp.md", f"# Ideal Customer Profile\n\n```json\n{json.dumps(icp, indent=2)}\n```")
        zipf.writestr("gtm_strategy.md", f"# Go-To-Market Strategy\n\n```json\n{json.dumps(gtm_analysis, indent=2)}\n```")

        # Add the media assets to the zip file
        for asset_path in media_assets:
            if os.path.exists(asset_path):
                zipf.write(asset_path, os.path.basename(asset_path))

    return f"Launchpad Kit saved to {zip_path}"
