"""
Test script to verify multi-file support works
Run this after installing dependencies
"""
import sys
import os

# Add project to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test all imports work"""
    print("Testing imports...")
    try:
        from app.ingestion.universal_loader import UniversalDocumentLoader
        from app.ingestion.chunking import TextChunker
        from app.ingestion.embeddings import EmbeddingGenerator
        print("✅ All imports successful")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        return False

def test_universal_loader():
    """Test universal loader initialization"""
    print("\nTesting Universal Loader...")
    try:
        from app.ingestion.universal_loader import UniversalDocumentLoader
        loader = UniversalDocumentLoader()
        
        # Check supported extensions
        expected = ['.pdf', '.docx', '.doc', '.xlsx', '.xls', '.csv', '.txt', '.md', '.pptx', '.ppt']
        actual = list(loader.SUPPORTED_EXTENSIONS.keys())
        
        if set(expected) == set(actual):
            print(f"✅ Supports {len(actual)} file types")
            return True
        else:
            print(f"❌ Extension mismatch. Expected {len(expected)}, got {len(actual)}")
            return False
    except Exception as e:
        print(f"❌ Loader test failed: {e}")
        return False

def test_chunker():
    """Test chunker with mock data"""
    print("\nTesting Chunker...")
    try:
        from app.ingestion.chunking import TextChunker
        chunker = TextChunker()
        
        # Mock document data (universal loader format)
        mock_doc = {
            "file_name": "test_document.docx",
            "text_by_page": {
                1: "This is page one content. " * 20,
                2: "This is page two content. " * 20
            },
            "file_type": "word"
        }
        
        chunks = chunker.chunk_document(mock_doc)
        
        if len(chunks) > 0:
            print(f"✅ Created {len(chunks)} chunks")
            print(f"   First chunk ID: {chunks[0]['chunk_id']}")
            print(f"   Has metadata: {bool(chunks[0]['metadata'])}")
            return True
        else:
            print("❌ No chunks created")
            return False
    except Exception as e:
        print(f"❌ Chunker test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_settings():
    """Test settings configuration"""
    print("\nTesting Settings...")
    try:
        from config.settings import DOCUMENTS_DIR, ALLOWED_FILE_EXTENSIONS
        
        print(f"✅ Documents directory: {DOCUMENTS_DIR}")
        print(f"✅ Allowed extensions: {len(ALLOWED_FILE_EXTENSIONS)}")
        
        expected_exts = ['.pdf', '.docx', '.doc', '.xlsx', '.xls', '.csv', '.txt', '.md', '.pptx', '.ppt']
        if set(ALLOWED_FILE_EXTENSIONS) == set(expected_exts):
            print("✅ All file types configured")
            return True
        else:
            print(f"❌ Extension mismatch in settings")
            return False
    except Exception as e:
        print(f"❌ Settings test failed: {e}")
        return False

def main():
    print("=" * 60)
    print("MULTI-FILE SUPPORT TEST")
    print("=" * 60)
    
    tests = [
        ("Imports", test_imports),
        ("Universal Loader", test_universal_loader),
        ("Settings", test_settings),
        ("Chunker", test_chunker),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} crashed: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print(f"\n{passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready.")
        print("\nNext steps:")
        print("1. python3 create_index.py")
        print("2. python3 -m app.main")
        print("3. streamlit run streamlit_app.py")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
