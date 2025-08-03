#!/usr/bin/env python3
"""
PDF Merger Script
Merges all PDF files in the same folder as this script into one PDF file.
"""

import os
import sys
from pathlib import Path
import argparse
from datetime import datetime

try:
    from PyPDF2 import PdfMerger
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

def install_pypdf2():
    """Provide instructions for installing PyPDF2."""
    print("PyPDF2 is required but not installed.")
    print("To install PyPDF2, run:")
    print("pip3 install PyPDF2")
    print("\nOr if you prefer the newer version:")
    print("pip3 install pypdf")

def get_script_directory():
    """Get the directory where this script is located."""
    return Path(__file__).parent.absolute()

def get_pdf_files(directory):
    """
    Get all PDF files in the specified directory, sorted by name.
    
    Args:
        directory (Path): Directory to search for PDF files
        
    Returns:
        list: List of PDF file paths
    """
    pdf_files = list(directory.glob("*.pdf"))
    # Sort files by name for consistent ordering
    pdf_files.sort(key=lambda x: x.name.lower())
    return pdf_files

def generate_output_filename(directory, pdf_files, custom_name=None):
    """
    Generate output filename for the merged PDF.
    
    Args:
        directory (Path): Directory where the file will be saved
        pdf_files (list): List of PDF files to determine first file name
        custom_name (str): Custom name for the output file
        
    Returns:
        Path: Output file path
    """
    if custom_name:
        if not custom_name.endswith('.pdf'):
            custom_name += '.pdf'
        return directory / custom_name
    
    # Generate name based on first file: "filename.pdf" becomes "filename_.pdf"
    if pdf_files:
        first_file = pdf_files[0]
        name_without_ext = first_file.stem  # Gets filename without extension
        return directory / f"{name_without_ext}_.pdf"
    
    # Fallback to timestamp if no files found
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return directory / f"merged_pdf_{timestamp}.pdf"

def merge_pdfs(output_file, pdf_files, exclude_output=True):
    """
    Merge multiple PDF files into one.
    
    Args:
        output_file (Path): Path for the output merged PDF
        pdf_files (list): List of PDF file paths to merge
        exclude_output (bool): Whether to exclude the output file from merging
        
    Returns:
        bool: True if successful, False otherwise
    """
    if exclude_output:
        # Remove the output file from the list if it exists
        pdf_files = [f for f in pdf_files if f.name != output_file.name]
    
    if not pdf_files:
        print("No PDF files found to merge.")
        return False
    
    print(f"Found {len(pdf_files)} PDF file(s) to merge:")
    for i, pdf_file in enumerate(pdf_files, 1):
        print(f"  {i}. {pdf_file.name}")
    
    print(f"\nMerging into: {output_file.name}")
    
    try:
        merger = PdfMerger()
        
        for pdf_file in pdf_files:
            print(f"Adding: {pdf_file.name}", end=" ... ")
            try:
                merger.append(str(pdf_file))
                print("✓")
            except Exception as e:
                print(f"✗ Error: {str(e)}")
                continue
        
        # Write the merged PDF
        print(f"Writing merged PDF...", end=" ")
        with open(output_file, 'wb') as output:
            merger.write(output)
        merger.close()
        print("✓")
        
        print(f"\n✓ Successfully merged {len(pdf_files)} PDF files into '{output_file.name}'")
        print(f"Output location: {output_file}")
        return True
        
    except Exception as e:
        print(f"\n✗ Error during merging: {str(e)}")
        return False

def main():
    parser = argparse.ArgumentParser(
        description="Merge all PDF files in the script's folder into one PDF",
        epilog="Example: python3 pdf_merger.py -o combined_document.pdf"
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Name for the output merged PDF file (default: auto-generated with timestamp)',
        metavar='OUTPUT_FILE'
    )
    
    parser.add_argument(
        '--list',
        action='store_true',
        help='List PDF files that would be merged without actually merging'
    )
    
    parser.add_argument(
        '--check-deps',
        action='store_true',
        help='Check if required dependencies are installed'
    )
    
    args = parser.parse_args()
    
    # Check dependencies if requested
    if args.check_deps:
        if PYPDF2_AVAILABLE:
            print("✓ PyPDF2 is installed and available")
            return 0
        else:
            install_pypdf2()
            return 1
    
    # Check if PyPDF2 is available
    if not PYPDF2_AVAILABLE:
        install_pypdf2()
        return 1
    
    # Get script directory and PDF files
    script_dir = get_script_directory()
    pdf_files = get_pdf_files(script_dir)
    
    print(f"Script location: {script_dir}")
    
    # Generate output filename
    output_file = generate_output_filename(script_dir, pdf_files, args.output)
    
    # Filter out the output file if it already exists
    available_pdfs = [f for f in pdf_files if f.name != output_file.name]
    
    if args.list:
        print(f"\nPDF files found in current directory:")
        if available_pdfs:
            for i, pdf_file in enumerate(available_pdfs, 1):
                print(f"  {i}. {pdf_file.name}")
            print(f"\nThese {len(available_pdfs)} files would be merged into: {output_file.name}")
        else:
            print("  No PDF files found.")
        return 0
    
    if not available_pdfs:
        print("No PDF files found in the script directory to merge.")
        return 1
    
    if len(available_pdfs) < 2:
        print("At least 2 PDF files are needed for merging.")
        return 1
    
    # Perform the merge
    success = merge_pdfs(output_file, available_pdfs)
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())
