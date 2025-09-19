# 🤖 Memory Augmented Language Assistant (MALA)

A comprehensive AI-powered study assistant that intelligently routes queries between mathematical computation, knowledge base search, and web information retrieval. Built for students, educators, and researchers who need multi-modal AI assistance in a single interface.

## ✨ Key Features

### 🧮 Smart Calculator
- Natural language math processing ("what is 2 plus 3")
- Advanced functions: factorial, square root, trigonometry, logarithms
- Secure AST-based expression evaluation prevents code injection
- Supports both symbolic (2^5) and word-based input

### 📚 Knowledge Base Search
- Upload and search through your study notes and documents
- Intelligent text chunking with overlap for context preservation
- Exact-match token-based relevance scoring
- Multi-document support with source attribution

### 🌐 Web Search Integration
- Dual search providers: OpenAI GPT-3.5-turbo and DuckDuckGo
- Automatic fallback between search engines
- AI-summarized responses for concise information
- Real-time information retrieval

### 🔀 Multi-Step Query Processing
- Complex query decomposition ("calculate 2^3 then search binary")
- Intelligent routing between processing modules
- Sequential task execution with combined results
- Supports natural language connectors (then, and then, semicolons)

### 🧪 Built-in Testing Suite
- Comprehensive test harness with 80%+ success rate validation
- Multiple test categories: Calculator, Natural Language, Greetings, Multi-Step, Knowledge Base
- Real-time demo readiness checking
- Automated quality assurance

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- OpenAI API key (optional but recommended for enhanced responses)
- 2GB+ RAM for optimal performance

### Installation
1. Clone the repository
   ```bash
   git clone https://github.com/yourusername/memory-augmented-language-assistant.git
   cd memory-augmented-language-assistant
   ```
2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
3. Set up environment variables (optional)
   ```bash
   # Create a .env file in the project root
   echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
   ```
4. Run the application
   ```bash
   streamlit run app.py
   ```
5. Open your browser to http://localhost:8501

### 📋 Requirements
Create a `requirements.txt` file with these dependencies:
```
streamlit>=1.28.0
openai>=1.3.0
python-dotenv>=1.0.0
duckduckgo-search>=3.9.0
```

## 🎯 Usage Examples

### Basic Interactions
- "hi" → "Hello! I'm Memory Augmented Language Assistant..."
- "hello" → Greeting response with capabilities overview
- "what can you do" → Feature explanation

### Mathematical Queries
- "calculate 2^5" → **[Calculator]** 32
- "what is factorial(5)" → **[Calculator]** 120
- "compute square root of 144" → **[Calculator]** 12.0
- "solve 3 times 4" → **[Calculator]** 12

### Knowledge Base Queries (after uploading documents)
- "what is machine learning" → **[Knowledge Base]** [relevant content from uploaded notes]
- "explain linear equations" → **[Knowledge Base - Summarized]** [AI summary of content]
- "impact of smoking" → **[Knowledge Base]** [health information from documents]

### Web Search Queries
- "what is purpose of life" → **[Web Search - OpenAI]** [philosophical response]
- "latest AI developments" → **[Web Search - DuckDuckGo]** [current information]
- "current weather" → **[Web Search]** [real-time data]

### Multi-Step Queries
- "calculate 2^3 then search binary" →
  ```
  **[Calculator]** 8
  ---
  **[Web Search - OpenAI]** [information about binary systems]
  ```
- "hi then calculate 2+2" →
  ```
  Hello! I'm Memory Augmented Language Assistant...
  ---
  **[Calculator]** 4
  ```

## 🏗️ Architecture

### Core Components
- **MALA Class**: Main orchestration with intelligent query routing
- **SafeCalculator**: AST-based mathematical expression processor
- **SimpleKnowledgeBase**: Document chunking and exact-match search
- **EnhancedWebSearch**: Multi-provider web search with fallback
- **Test Harness**: Comprehensive validation suite

### Query Processing Flow
1. Query Parsing: Split multi-step queries using natural language separators
2. Step Classification: Determine if step is greeting, calculation, fact query, or general
3. Route Selection: Direct to appropriate processing module
4. Response Generation: Format and combine results
5. Quality Check: Validate response relevance and accuracy

## ⚙️ Configuration

### Environment Variables
| Variable            | Description                                    | Required | Default |
|---------------------|------------------------------------------------|----------|---------|
| OPENAI_API_KEY      | OpenAI API key for enhanced search responses   | No       | None    |

### Customization Options
- **Knowledge Base Chunk Size**: Modify `chunk_size = 200` in `SimpleKnowledgeBase.add_document()`
- **Search Relevance Threshold**: Adjust `score > 0.4` in `MALA._process_step()`
- **Query Length Limit**: Change `len(query) > 10000` for different input limits
- **Response Truncation**: Modify truncation lengths in response formatting

## 🧪 Testing & Quality Assurance
The application includes a comprehensive test suite accessible through the web interface:

### Test Categories
- **Calculator Basic**: `calculate 2 + 3`, `calculate factorial(5)`, `calculate 2^5`
- **Natural Language**: `what is 5 plus 3`, `compute square root of 144`, `solve 3 times 4`
- **Greetings**: `hi`, `hello`, `what can you do`
- **Multi-Step**: `calculate 2^3 then search binary`, `hi then calculate 2+2`
- **Knowledge Base**: Document search accuracy with various query types

### Demo Validation
The "COMPREHENSIVE DEMO CHECK" validates core functionality with:
- 80%+ success rate requirement for demo readiness
- Real-time success/failure indicators
- Automated quality scoring

## 📊 Performance Metrics
| Component      | Response Time | Memory Usage         | Accuracy  |
|---------------|---------------|----------------------|-----------|
| Calculator     | 1-5ms         | Minimal              | 99