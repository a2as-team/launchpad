import zipfile
import os
from pydantic import BaseModel, Field
import json
from fpdf import FPDF

class ZipToolInput(BaseModel):
    product_analysis: dict = Field(description="The product analysis data.")
    icp: dict = Field(description="The ICP data.")
    gtm_analysis: dict = Field(description="The GTM analysis data.")
    media_assets: list[str] = Field(description="A list of paths to the generated media assets.")

def create_launchpad_kit_zip(product_analysis: dict, icp: dict, gtm_analysis: dict, media_assets: list[str], pdf_path: str) -> str:
    """
    Creates a zip file containing the Launchpad Kit assets.

    Args:
        product_analysis: The product analysis data.
        icp: The ICP data.
        gtm_analysis: The GTM analysis data.
        media_assets: A list of paths to the generated media assets.
        pdf_path: The path to the generated PDF report.

    Returns:
        The path to the generated zip file.
    """
    output_dir = "output"
    zip_path = os.path.join(output_dir, "launchpad_kit.zip")

    with zipfile.ZipFile(zip_path, 'w') as zipf:
        # Add the PDF report to the zip file
        if os.path.exists(pdf_path):
            zipf.write(pdf_path, os.path.basename(pdf_path))

        # Add the media assets to the zip file
        for asset_path in media_assets:
            if os.path.exists(asset_path):
                zipf.write(asset_path, os.path.basename(asset_path))

    return f"Launchpad Kit saved to {zip_path}"

def create_pdf_report(product_analysis: dict, icp: dict, gtm_analysis: dict) -> str:
    """
    Creates a PDF report from the product analysis, ICP, and GTM analysis data.

    Args:
        product_analysis: The product analysis data.
        icp: The ICP data.
        gtm_analysis: The GTM analysis data.

    Returns:
        The path to the generated PDF file.
    """
    output_dir = "output"
    pdf_path = os.path.join(output_dir, "launchpad_kit_report.pdf")

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    pdf.cell(200, 10, txt="Launchpad Kit Report", ln=True, align='C')

    pdf.cell(200, 10, txt="Product Analysis", ln=True, align='L')
    pdf.multi_cell(0, 10, txt=json.dumps(product_analysis, indent=2))

    pdf.cell(200, 10, txt="Ideal Customer Profile", ln=True, align='L')
    pdf.multi_cell(0, 10, txt=json.dumps(icp, indent=2))

    pdf.cell(200, 10, txt="Go-To-Market Strategy", ln=True, align='L')
    pdf.multi_cell(0, 10, txt=json.dumps(gtm_analysis, indent=2))

    pdf.output(pdf_path)

    return f"PDF report saved to {pdf_path}"