"""
Create Pinecone Index
Run this once before starting the application
"""
import os
import time
from pinecone import Pinecone, ServerlessSpec
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_index():
    """Create Pinecone index for the RAG system"""
    
    # Get API key
    api_key = os.getenv("PINECONE_API_KEY")
    if not api_key:
        print("❌ ERROR: PINECONE_API_KEY not found in .env file")
        print("Please add your Pinecone API key to .env file")
        return False
    
    # Initialize Pinecone
    print("🔄 Connecting to Pinecone...")
    pc = Pinecone(api_key=api_key)
    
    # Index configuration
    index_name = "company-knowledge-base"
    dimension = 1536  # OpenAI text-embedding-3-small dimension
    metric = "cosine"
    
    # Check if index already exists
    existing_indexes = [idx.name for idx in pc.list_indexes()]
    
    if index_name in existing_indexes:
        print(f"✅ Index '{index_name}' already exists!")
        
        # Get index stats
        index = pc.Index(index_name)
        stats = index.describe_index_stats()
        print(f"   Dimension: {stats.dimension}")
        print(f"   Total vectors: {stats.total_vector_count}")
        print(f"   Metric: cosine")
        print("\nℹ️  You can skip to starting the API")
        return True
    
    # Create new index
    print(f"🔄 Creating index '{index_name}'...")
    print(f"   Dimension: {dimension}")
    print(f"   Metric: {metric}")
    print(f"   Spec: Serverless (AWS us-east-1)")
    
    try:
        pc.create_index(
            name=index_name,
            dimension=dimension,
            metric=metric,
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1"
            )
        )
        
        print("✅ Index created successfully!")
        print("\n⏳ Waiting 60 seconds for index to initialize...")
        print("   (This is required for Pinecone free tier)")
        
        # Wait for index to be ready
        for i in range(60, 0, -10):
            print(f"   {i} seconds remaining...")
            time.sleep(10)
        
        print("\n✅ Index is ready!")
        print("\n🚀 Next steps:")
        print("   1. python -m app.main              (Start API)")
        print("   2. streamlit run streamlit_app.py  (Start UI)")
        
        return True
        
    except Exception as e:
        print(f"❌ ERROR creating index: {str(e)}")
        print("\nPossible issues:")
        print("   - Invalid API key")
        print("   - Network connection problem")
        print("   - Pinecone service issue")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("Pinecone Index Setup")
    print("=" * 60)
    print()
    
    success = create_index()
    
    print()
    print("=" * 60)
    
    if success:
        print("✅ Setup Complete!")
    else:
        print("❌ Setup Failed - Please fix errors and try again")
    
    print("=" * 60)