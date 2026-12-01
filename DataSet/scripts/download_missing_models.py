#!/usr/bin/env python3
"""
Download Missing Models for DataSet
Automatically download models needed by the dataset that are not yet in downloads/
"""

import json
import os
import sys
from pathlib import Path

# Add BioLLM to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from BioLLM.agent.download_tool import DownloadTool

def get_dataset_models(dataset_path):
    """
    Extract all unique model names from the dataset
    
    Args:
        dataset_path: Path to Complete_Dataset.json
        
    Returns:
        dict: Model names and their usage counts
    """
    with open(dataset_path) as f:
        data = json.load(f)
    
    models = {}
    for entry in data['entries']:
        model_name = entry['model']['name']
        models[model_name] = models.get(model_name, 0) + 1
    
    return models

def get_downloaded_models(downloads_dir):
    """
    Get list of already downloaded models
    
    Args:
        downloads_dir: Path to downloads directory
        
    Returns:
        set: Set of downloaded model names (without extension)
    """
    downloaded = set()
    if os.path.exists(downloads_dir):
        for filename in os.listdir(downloads_dir):
            if filename.endswith('.mat') or filename.endswith('.xml') or filename.endswith('.json'):
                # Remove extension
                model_name = os.path.splitext(filename)[0]
                downloaded.add(model_name)
                # Also add lowercase version for matching
                downloaded.add(model_name.lower())
    
    return downloaded

def normalize_model_name(name):
    """Normalize model name for comparison"""
    return name.lower().replace('_', '').replace('-', '')

def is_model_downloaded(model_name, downloaded_models):
    """
    Check if a model is already downloaded
    
    Args:
        model_name: Model name to check
        downloaded_models: Set of downloaded model names
        
    Returns:
        bool: True if model is downloaded
    """
    # Check exact match
    if model_name in downloaded_models:
        return True
    
    # Check lowercase match
    if model_name.lower() in downloaded_models:
        return True
    
    # Check normalized match
    normalized = normalize_model_name(model_name)
    for downloaded in downloaded_models:
        if normalized == normalize_model_name(downloaded):
            return True
    
    return False

def get_bigg_model_name(model_name):
    """
    Map dataset model names to BiGG database model names
    
    Args:
        model_name: Model name from dataset
        
    Returns:
        str: BiGG database model name
    """
    # Common mappings
    mappings = {
        'e_coli_core': 'e_coli_core',
        'iAF1260': 'iAF1260',
        'iJO1366': 'iJO1366',
        'iMM904': 'iMM904',
        'iND750': 'iND750',
        'Yeast5': 'iMM904',  # Yeast5 is often called iMM904 in BiGG
        'Recon3D': 'Recon3D',
        'Recon1': 'Recon1'
    }
    
    return mappings.get(model_name, model_name)

def download_model(model_name, download_tool):
    """
    Download a specific model using the download tool
    
    Args:
        model_name: Name of model to download
        download_tool: DownloadTool instance
        
    Returns:
        tuple: (success: bool, message: str, file_path: str)
    """
    print(f"\n{'='*80}")
    print(f"Attempting to download: {model_name}")
    print(f"{'='*80}")
    
    try:
        # Get BiGG model name
        bigg_name = get_bigg_model_name(model_name)
        print(f"BiGG database name: {bigg_name}")
        
        # Use the correct method: download_model_from_name
        result = download_tool.download_model_from_name(bigg_name)
        
        if result.get('success'):
            message = result.get('message', 'Downloaded successfully')
            file_path = result.get('file_path', '')
            return True, message, file_path
        else:
            error_msg = result.get('message', 'Download failed')
            return False, error_msg, None
            
    except Exception as e:
        error_msg = f"Error downloading {model_name}: {str(e)}"
        print(error_msg)
        return False, error_msg, None

def update_biosimulation_models(model_name, biosimulation_path):
    """
    Add model to BiosimulationModels.txt if not already present
    
    Args:
        model_name: Model name to add
        biosimulation_path: Path to BiosimulationModels.txt
    """
    try:
        # Read existing content
        with open(biosimulation_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # Check if model already exists
        existing_models = set()
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                model = line.split('#')[0].strip()
                existing_models.add(model)
        
        # Add model if not exists
        if model_name not in existing_models:
            # Add to end of file
            with open(biosimulation_path, 'a', encoding='utf-8') as f:
                f.write(f"{model_name}  # Downloaded from BiGG database for DataSet evaluation\n")
            print(f"✅ Added {model_name} to BiosimulationModels.txt")
        else:
            print(f"ℹ️  {model_name} already in BiosimulationModels.txt")
            
    except Exception as e:
        print(f"⚠️  Error updating BiosimulationModels.txt: {e}")

def main():
    """Main execution function"""
    print("="*80)
    print("DOWNLOADING MISSING MODELS FOR DATASET")
    print("="*80)
    
    # Set paths
    project_root = Path(__file__).parent.parent.parent
    dataset_path = project_root / "DataSet" / "Summary" / "Complete_Dataset.json"
    downloads_dir = project_root / "downloads"
    biosimulation_path = project_root / "BioLLM" / "BiosimulationModels.txt"
    
    # Create downloads directory if not exists
    downloads_dir.mkdir(exist_ok=True)
    
    print(f"\nProject root: {project_root}")
    print(f"Dataset: {dataset_path}")
    print(f"Downloads: {downloads_dir}")
    print(f"Models list: {biosimulation_path}")
    
    # Get dataset models
    print("\n" + "="*80)
    print("ANALYZING DATASET MODELS")
    print("="*80)
    
    dataset_models = get_dataset_models(dataset_path)
    print(f"\nModels used in dataset:")
    for model, count in sorted(dataset_models.items(), key=lambda x: -x[1]):
        print(f"  {model}: {count} entries")
    
    # Get downloaded models
    print("\n" + "="*80)
    print("CHECKING DOWNLOADED MODELS")
    print("="*80)
    
    downloaded_models = get_downloaded_models(downloads_dir)
    print(f"\nAlready downloaded models:")
    for model in sorted(downloaded_models):
        print(f"  ✅ {model}")
    
    # Identify missing models
    print("\n" + "="*80)
    print("IDENTIFYING MISSING MODELS")
    print("="*80)
    
    missing_models = []
    for model, count in sorted(dataset_models.items(), key=lambda x: -x[1]):
        if not is_model_downloaded(model, downloaded_models):
            missing_models.append((model, count))
            print(f"  ❌ {model} ({count} entries) - MISSING")
        else:
            print(f"  ✅ {model} ({count} entries) - Available")
    
    if not missing_models:
        print("\n✅ All models are already downloaded!")
        return
    
    # Download missing models
    print("\n" + "="*80)
    print(f"DOWNLOADING {len(missing_models)} MISSING MODELS")
    print("="*80)
    
    download_tool = DownloadTool()
    
    results = {
        'success': [],
        'failed': []
    }
    
    for model_name, entry_count in missing_models:
        print(f"\nModel: {model_name} (used in {entry_count} entries)")
        success, message, file_path = download_model(model_name, download_tool)
        
        if success:
            results['success'].append((model_name, file_path))
            # Update BiosimulationModels.txt
            update_biosimulation_models(model_name, biosimulation_path)
        else:
            results['failed'].append((model_name, message))
    
    # Print final summary
    print("\n" + "="*80)
    print("DOWNLOAD SUMMARY")
    print("="*80)
    
    print(f"\n✅ Successfully downloaded: {len(results['success'])}")
    for model, file_path in results['success']:
        print(f"   - {model}")
        if file_path:
            print(f"     File: {file_path}")
    
    if results['failed']:
        print(f"\n❌ Failed to download: {len(results['failed'])}")
        for model, message in results['failed']:
            print(f"   - {model}")
            print(f"     Reason: {message[:100]}...")
    
    # Final status
    print("\n" + "="*80)
    if not results['failed']:
        print("✅ ALL MODELS SUCCESSFULLY DOWNLOADED!")
    else:
        print(f"⚠️  {len(results['success'])} succeeded, {len(results['failed'])} failed")
    print("="*80)

if __name__ == "__main__":
    main()


