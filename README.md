# API Key fr qdrent
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.QcBL07YvsaIPKuDuZZh-ZFRb_3NSt-TMNdmNyiKpY9Q

## usage

### Python
```python
from qdrant_client import QdrantClient

qdrant_client = QdrantClient(
    url="https://642fb2c9-478b-48ed-8b8b-2f3fc19c746c.eu-west-2-0.aws.cloud.qdrant.io:6333", 
    api_key="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJhY2Nlc3MiOiJtIn0.QcBL07YvsaIPKuDuZZh-ZFRb_3NSt-TMNdmNyiKpY9Q",
)

print(qdrant_client.get_collections())
```

# Sample Questions for Testing Your RAG System

## Questions about RAG Systems (Article 1):
1. What are the two main phases of a RAG system and how do they work together?
2. What are the key benefits and limitations of RAG systems compared to traditional LLMs?
3. Explain the difference between dense retrieval, sparse retrieval, and hybrid retrieval strategies.
4. What are the main considerations when choosing a vector database for a RAG system?
5. How do different chunking strategies affect RAG performance?

## Questions about Angular Performance (Article 2):
1. What is the difference between Angular's Default and OnPush change detection strategies?
2. How can you optimize Angular applications using NgZone and running operations outside Angular's zone?
3. What are the benefits of implementing lazy loading in Angular applications?
4. Explain how virtual scrolling helps with performance in large lists.
5. What are trackBy functions and why are they important for *ngFor optimization?

## Questions about React State Management (Article 3):
1. When should you use Redux/RTK versus Zustand for state management in React?
2. What are the advantages of atomic state management with Jotai?
3. How does TanStack Query handle server state differently from client state management solutions?
4. What is state colocation and why is it important in React applications?
5. Compare the benefits and drawbacks of using Context API versus external state management libraries.

## Questions about Vector Databases (Article 4):
1. What are the key differences between Pinecone, Weaviate, Qdrant, and Chroma?
2. When would you choose a managed service like Pinecone over a self-hosted solution like Qdrant?
3. What unique capabilities does Weaviate offer compared to other vector databases?
4. How do performance characteristics differ between these vector database solutions?
5. What factors should you consider when selecting a vector database for your use case?

## Questions about AI-Powered Applications (Article 5):
1. What are the main components of an AI-native application stack?
2. How does a multi-agent system architecture work and when should you use it?
3. What are the key considerations for monitoring and observability in AI applications?
4. How can you implement cost optimization strategies for AI applications?
5. What security and privacy concerns are specific to AI-powered applications?

## Cross-Article Questions:
1. How would you integrate a vector database like Qdrant with a RAG system built in React?
2. What performance optimization techniques from Angular could be applied to React applications handling AI-generated content?
3. How would you implement a RAG system using different state management approaches in React?
4. What are the trade-offs between using a managed vector database service versus self-hosting when building AI applications?
5. How do the monitoring requirements for AI applications differ from traditional web application monitoring?