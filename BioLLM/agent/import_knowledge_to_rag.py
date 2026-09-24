#!/usr/bin/env python3
"""
Tool to import knowledge documents from BioLLM/Agent Prompts/Knowledge to RAG knowledge base

This script reads all .txt files from the Knowledge folder and adds them to the Chroma vector store.
"""

import os
import sys
from pathlib import Path
from typing import List
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from BioLLM.config import API_KEY, BASE_URL


def load_knowledge_documents(knowledge_folder: Path) -> List[Document]:
    """
    Load all .txt files from the knowledge folder and convert them to Document objects.
    
    Args:
        knowledge_folder: Path to the Knowledge folder
        
    Returns:
        List of Document objects
    """
    documents = []
    
    if not knowledge_folder.exists():
        print(f"⚠️  Knowledge folder not found: {knowledge_folder}")
        return documents
    
    # Find all .txt files
    txt_files = list(knowledge_folder.glob("*.txt"))
    
    if not txt_files:
        print(f"⚠️  No .txt files found in {knowledge_folder}")
        return documents
    
    print(f"📚 Found {len(txt_files)} knowledge document(s):")
    
    for txt_file in txt_files:
        try:
            with open(txt_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Create Document with metadata
            doc = Document(
                page_content=content,
                metadata={
                    "source": str(txt_file),
                    "title": txt_file.stem,
                    "type": "knowledge_base"
                }
            )
            documents.append(doc)
            print(f"  ✅ Loaded: {txt_file.name} ({len(content)} characters)")
            
        except Exception as e:
            print(f"  ❌ Error loading {txt_file.name}: {e}")
    
    return documents


def add_documents_to_rag(documents: List[Document], knowledge_base_path: Path):
    """
    Add documents to the RAG knowledge base (Chroma vector store).
    
    Args:
        documents: List of Document objects to add
        knowledge_base_path: Path to the knowledge base directory
    """
    if not documents:
        print("⚠️  No documents to add")
        return
    
    try:
        # Initialize embeddings
        print(f"\n🔗 Initializing embeddings...")
        embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=API_KEY,
            openai_api_base=BASE_URL if BASE_URL else None
        )
        
        # Initialize or load existing vector store
        print(f"📁 Knowledge base path: {knowledge_base_path}")
        
        if knowledge_base_path.exists() and any(knowledge_base_path.iterdir()):
            print("📖 Loading existing vector store...")
            vectorstore = Chroma(
                persist_directory=str(knowledge_base_path),
                embedding_function=embeddings
            )
            
            # Check existing document count
            try:
                collection = vectorstore._collection
                existing_count = collection.count()
                print(f"  Existing documents in knowledge base: {existing_count}")
            except Exception as e:
                print(f"  ⚠️  Could not count existing documents: {e}")
                existing_count = 0
        else:
            print("🆕 Creating new vector store...")
            knowledge_base_path.mkdir(parents=True, exist_ok=True)
            vectorstore = Chroma(
                persist_directory=str(knowledge_base_path),
                embedding_function=embeddings
            )
            existing_count = 0
        
        # Add documents
        print(f"\n➕ Adding {len(documents)} document(s) to knowledge base...")
        vectorstore.add_documents(documents)
        
        # Note: Chroma 0.4.x+ automatically persists documents, no need to call persist()
        
        # Verify addition
        try:
            collection = vectorstore._collection
            new_count = collection.count()
            added_count = new_count - existing_count
            print(f"✅ Successfully added {added_count} document(s)")
            print(f"📊 Total documents in knowledge base: {new_count}")
        except Exception as e:
            print(f"⚠️  Could not verify document count: {e}")
            print(f"✅ Documents added (verification skipped)")
        
    except Exception as e:
        print(f"❌ Error adding documents to RAG: {e}")
        import traceback
        traceback.print_exc()
        raise


def main():
    """Main function to import knowledge documents to RAG."""
    print("=" * 80)
    print("RAG Knowledge Base Import Tool")
    print("=" * 80)
    print()
    
    # Determine paths
    script_dir = Path(__file__).parent
    project_root = script_dir.parent.parent
    knowledge_folder = script_dir.parent / "Agent Prompts" / "Knowledge"
    knowledge_base_path = project_root / "knowledge_base"
    
    print(f"📂 Knowledge folder: {knowledge_folder}")
    print(f"📂 Knowledge base path: {knowledge_base_path}")
    print()
    
    # Load documents
    documents = load_knowledge_documents(knowledge_folder)
    
    if not documents:
        print("\n⚠️  No documents to import. Exiting.")
        return
    
    # Add to RAG
    print()
    add_documents_to_rag(documents, knowledge_base_path)
    
    print()
    print("=" * 80)
    print("Import Complete!")
    print("=" * 80)
    print()
    print("The knowledge documents have been added to the RAG knowledge base.")
    print("They will be available for retrieval in FBA configuration and other tasks.")


if __name__ == "__main__":
    main()

