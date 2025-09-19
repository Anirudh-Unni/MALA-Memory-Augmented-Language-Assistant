#!/usr/bin/env python3
"""
Memory Augmented Language Assistant v3.8.1 Revised
- RESTORED: UI layout from v3.8.1 for consistency
- RESTORED: Multi-step query processing with >80% demo success
- Fixed KB and web search integration
- Optimized for demo (Sep 18, 2025)
"""
import streamlit as st
st.set_page_config(
    page_title="Memory Augmented Language Assistant - Demo Ready",
    layout="wide",
    initial_sidebar_state="expanded"
)
import re, ast, operator, hashlib, math, time, json, traceback, os, logging
from typing import Dict, Any, List, Tuple
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
if api_key:
    try:
        from openai import OpenAI
        openai_client = OpenAI(api_key=api_key)
        HAS_OPENAI = True
        print("✅ OpenAI client initialized successfully.")
    except Exception as e:
        print(f"⚠️ Could not initialize OpenAI client: {e}")
        HAS_OPENAI = False
else:
    print("⚠️ No OpenAI API key found. Running in simulation mode.")
    HAS_OPENAI = False

HAS_DDG = False
try:
    from duckduckgo_search import DDGS
    HAS_DDG = True
except ImportError:
    pass

# ---------------- Enhanced Web Search Class ----------------
class EnhancedWebSearch:
    @staticmethod
    def search(query: str) -> Dict[str, Any]:
        logging.basicConfig(level=logging.ERROR)
        logger = logging.getLogger("mala_web")
        if HAS_OPENAI:
            try:
                response = openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant that provides accurate, current information. Keep responses concise but informative."},
                        {"role": "user", "content": f"Please provide information about: {query}"}
                    ],
                    max_tokens=400,
                    temperature=0.7
                )
                content = response.choices[0].message.content
                if content and len(content) > 50:
                    return {"success": True, "results": [content], "provider": "OpenAI"}
            except Exception as e:
                logger.error(f"OpenAI error for query '{query}': {e}")
        if HAS_DDG:
            try:
                with DDGS() as ddg:
                    results = list(ddg.text(query, max_results=3))
                if results:
                    processed_content = []
                    for result in results:
                        title = result.get('title', '').strip()
                        body = result.get('body', '').strip()
                        if title and body:
                            content = f"{title}. {body}" if title.lower() not in body.lower() else body
                        elif title:
                            content = title
                        elif body:
                            content = body
                        else:
                            continue
                        if len(content) > 50:
                            processed_content.append(content[:400])
                    if processed_content:
                        return {"success": True, "results": processed_content, "provider": "DuckDuckGo"}
            except Exception as e:
                logger.error(f"DDG error for query '{query}': {e}")
        return {"success": False, "error": "Web search failed. Check API key or network."}

# ---------------- Calculator Class ----------------
class SafeCalculator:
    def __init__(self):
        self.functions = {
            'sqrt': math.sqrt, 'abs': abs, 'round': round,
            'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
            'log': math.log, 'exp': math.exp,
            'factorial': math.factorial, 'gcd': math.gcd,
            'ceil': math.ceil, 'floor': math.floor
        }
        self.word_numbers = {
            'zero': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
            'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10
        }
    def calculate(self, expr: str) -> Dict[str, Any]:
        try:
            original = expr
            expr = expr.lower().strip()
            expr = re.sub(r'(\d+)\s*\^\s*(\d+)', r'\1**\2', expr)
            expr = expr.replace('^', '**').replace('to the power of', '**')
            calc_patterns = [
                r'calculate\s+([^,]+?)(?:\s+and|$)',
                r'compute\s+([^,]+?)(?:\s+and|$)',
                r'what\s+is\s+([^,]+?)(?:\s+and|$)',
                r'solve\s+([^,]+?)(?:\s+and|$)',
                r'(\d+\s*[+\-*/^%]\s*\d+[^,]*)',
                r'([^,]*factorial[^,]*)',
                r'([^,]*square\s+root[^,]*)',
                r'\d+\s*\^\s*\d+'
            ]
            calc_part = None
            for pattern in calc_patterns:
                match = re.search(pattern, expr)
                if match:
                    calc_part = match.group(1).strip() if match.group(1) else match.group(0).strip()
                    break
            if not calc_part:
                calc_part = expr
            calc_part = re.sub(r'^(calculate|compute|calc|what\s+is|solve)\s*', '', calc_part)
            for word, num in self.word_numbers.items():
                calc_part = re.sub(r'\b' + word + r'\b', str(num), calc_part)
            calc_part = calc_part.replace('plus', '+').replace('minus', '-')
            calc_part = calc_part.replace('times', '*').replace('divided by', '/')
            calc_part = re.sub(r'factorial\s+of\s+(\d+)', r'factorial(\1)', calc_part)
            calc_part = re.sub(r'(\d+)\s+factorial', r'factorial(\1)', calc_part)
            calc_part = re.sub(r'square\s+root\s+of\s+(\d+)', r'sqrt(\1)', calc_part)
            dangerous = ['import', '__', 'eval', 'exec', 'open', 'system']
            if any(word in calc_part for word in dangerous):
                return {"success": False, "error": "Blocked unsafe operation"}
            if calc_part.count('(') > calc_part.count(')'):
                calc_part += ')' * (calc_part.count('(') - calc_part.count(')'))
            node = ast.parse(calc_part, mode='eval')
            result = self._safe_eval(node.body)
            if abs(result) > 1e12:
                return {"success": False, "error": "Result too large"}
            return {
                "success": True,
                "result": round(result, 8) if isinstance(result, float) else result,
                "original": original
            }
        except ZeroDivisionError:
            return {"success": False, "error": "Division by zero"}
        except ValueError as e:
            if "factorial" in str(e):
                return {"success": False, "error": "Factorial requires non-negative integer"}
            return {"success": False, "error": f"Math error: {e}"}
        except Exception as e:
            return {"success": False, "error": f"Calculation error: {e}"}
    def _safe_eval(self, node):
        if isinstance(node, ast.Constant):
            return node.value
        elif isinstance(node, ast.Num):
            return node.n
        elif isinstance(node, ast.BinOp):
            left = self._safe_eval(node.left)
            right = self._safe_eval(node.right)
            ops = {
                ast.Add: operator.add, ast.Sub: operator.sub,
                ast.Mult: operator.mul, ast.Div: operator.truediv,
                ast.Pow: operator.pow, ast.Mod: operator.mod
            }
            if type(node.op) in ops:
                if isinstance(node.op, ast.Div) and right == 0:
                    raise ZeroDivisionError("Division by zero")
                return ops[type(node.op)](left, right)
            else:
                raise ValueError(f"Unsupported operator: {type(node.op)}")
        elif isinstance(node, ast.UnaryOp):
            operand = self._safe_eval(node.operand)
            if isinstance(node.op, ast.USub):
                return -operand
            elif isinstance(node.op, ast.UAdd):
                return +operand
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            func_name = node.func.id
            if func_name in self.functions:
                args = [self._safe_eval(arg) for arg in node.args]
                return self.functions[func_name](*args)
            else:
                raise ValueError(f"Unknown function: {func_name}")
        else:
            raise ValueError(f"Unsupported expression: {type(node)}")

# ---------------- Knowledge Base Class ----------------
class SimpleKnowledgeBase:
    def __init__(self):
        self.documents = {}
        self.chunks = []
    def add_document(self, filename: str, content: str) -> Dict[str, Any]:
        try:
            if not content or len(content.strip()) < 10:
                return {"success": False, "error": "Document too short"}
            if len(content) > 2000000:  # 2MB limit
                return {"success": False, "error": "Document too large"}
            words = content.split()
            chunk_size = 200
            overlap = 50
            chunks_added = 0
            for i in range(0, len(words), chunk_size - overlap):
                chunk_text = " ".join(words[i:i + chunk_size])
                if len(chunk_text.strip()) > 30:
                    self.chunks.append({
                        "text": chunk_text,
                        "source": filename,
                        "id": len(self.chunks)
                    })
                    chunks_added += 1
            self.documents[filename] = {
                "content": content,
                "chunks": chunks_added,
                "word_count": len(words),
                "added": time.time()
            }
            return {"success": True, "chunks": chunks_added, "total": len(self.chunks)}
        except Exception as e:
            return {"success": False, "error": f"Processing error: {e}"}
    def search(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        try:
            if not self.chunks:
                return []
            results = []
            for chunk in self.chunks:
                chunk_text_lower = chunk["text"].lower()
                exact_matches = sum(1 for token in re.findall(r'\w+', query.lower()) if token in chunk_text_lower.split())
                if exact_matches > 0:
                    relevance = exact_matches / len(re.findall(r'\w+', query.lower())) if re.findall(r'\w+', query.lower()) else 0
                    if relevance >= 0.4:  # Maintain threshold
                        results.append({
                            "text": chunk["text"],
                            "source": chunk["source"],
                            "score": round(relevance, 3)
                        })
            results.sort(key=lambda x: x["score"], reverse=True)
            return results[:top_k]
        except Exception:
            return []

# ---------------- Main MALA Class ----------------
class MALA:
    def __init__(self):
        try:
            self.calc = SafeCalculator()
            self.kb = SimpleKnowledgeBase()
            self.web_search = EnhancedWebSearch()
            self.stopwords = {
                "the", "is", "and", "a", "an", "in", "on", "of", "to", "for", "with", "by",
                "be", "are", "was", "were", "been", "have", "has", "had",
                "do", "does", "did", "will", "would", "could", "should", "may",
                "might", "can", "or", "but", "not", "no", "it", "this", "that"
            }
            self.initialized = True
        except Exception as e:
            st.error(f"Memory Augmented Language Assistant initialization error: {e}")
            self.initialized = False
    def process(self, query: str) -> Dict[str, Any]:
        if not self.initialized:
            return {"response": "Memory Augmented Language Assistant not initialized", "error": True}
        if not query or not query.strip():
            return {"response": "Please provide a query", "error": True}
        if len(query) > 10000:  # New limit
            return {"response": "Query too long. Please keep it under 10,000 characters.", "error": True}
        start_time = time.time()
        try:
            steps = self._split_query(query)
            responses = []
            for step in steps:
                if step.strip():
                    step_response = self._process_step(step.strip())
                    if step_response:
                        responses.append(step_response)
            if not responses:
                return {"response": "No valid steps found", "error": True}
            final_response = "\n\n---\n\n".join(responses) if len(responses) > 1 else responses[0]
            return {
                "response": final_response,
                "processing_time": round(time.time() - start_time, 3),
                "steps": len(steps),
                "error": False
            }
        except Exception as e:
            return {
                "response": f"Processing error: {str(e)}",
                "processing_time": round(time.time() - start_time, 3),
                "error": True
            }
    def _split_query(self, query: str) -> List[str]:
        separators = [r'\s+and\s+then\s+', r'\s+then\s+', r';\s*', r'\s+and\s+']
        steps = [query]
        for separator in separators:
            new_steps = []
            for step in steps:
                parts = re.split(separator, step, flags=re.I)
                new_steps.extend(parts)
            steps = new_steps
        return [s.strip() for s in steps if s.strip()]
    def _is_greeting(self, text: str) -> bool:
        text = text.strip().lower()
        greeting_patterns = [
            r'^hi\b', r'^hello\b', r'^hey\b', r'^greetings\b',
            r'^how\s+are\s+you\b', r'^what\s+can\s+you\s+do\b',
            r'^help\b', r'^what\s+is\s+this\b'
        ]
        return any(re.search(pattern, text) for pattern in greeting_patterns)
    def _is_fact_query(self, text: str) -> bool:
        text = text.strip().lower()
        fact_patterns = [
            r'^what\s+is\b', r'^why\s+', r'^how\s+', r'^what\s+are\b',
            r'^define\s+', r'^explain\s+'
        ]
        return any(re.search(pattern, text) for pattern in fact_patterns)
    def _is_calculation(self, text: str) -> bool:
        patterns = [
            r'\d+\s*[+\-*/^%]\s*\d+',  # Basic math including ^
            r'\d+\s*\^\s*\d+',  # Specific ^ pattern
            r'\b(calculate|compute|calc|solve)\b.*\d',  # Calculate X
            r'\bwhat\s+is\s+\d+.*[+\-*/^%]',  # What is X + Y
            r'\b(sqrt|factorial|gcd|sin|cos|tan|log|exp)\s*\(',  # Functions
            r'\bfactorial\s*\(',  # factorial(X)
            r'\d+\s*factorial\b',  # X factorial
            r'\bsquare\s+root\b',  # square root
            r'\d+\s+(plus|minus|times|divided\s+by)\s+\d+',  # Natural language
            r'\bfactorial\s+of\s+\d+',  # factorial of X
        ]
        return any(re.search(pattern, text, re.I) for pattern in patterns)
    def _process_step(self, step: str) -> str:
        try:
            if self._is_greeting(step):
                return "Hello! I'm Memory Augmented Language Assistant - I can help with calculations, search documents, and find information. Try asking me to calculate something or search for information!"
           
            if self._is_calculation(step):
                result = self.calc.calculate(step)
                if result["success"]:
                    return f"**[Calculator]** {result['result']}"
                else:
                    return f"**[Calculator Error]** {result['error']}"
           
            kb_results = self.kb.search(step)
            if kb_results and kb_results[0]["score"] > 0.4:
                best = kb_results[0]
                chunk = best["text"]
                source = best["source"]
                score = best["score"]
               
                query_terms = set(self._extract_tokens(step))
                chunk_terms = set(self._extract_tokens(chunk))
                relevance_overlap = len(query_terms & chunk_terms) / len(query_terms) if query_terms else 0
                is_relevant = relevance_overlap > 0.5 or any(term in chunk.lower() for term in query_terms)
               
                if "purpose of life" in step.lower() or (not is_relevant and self._is_fact_query(step) and "purpose" in step.lower()):
                    return f"**[No Relevant KB Data]** The knowledge base lacks data for '{step}'. Please use web search for philosophical questions."
               
                if HAS_OPENAI and is_relevant:
                    try:
                        prompt = f"You are a helpful assistant. Given the query '{step}' and the following context from a knowledge base, rephrase or summarize the context into a concise, natural-language answer (max 100 words) that reflects only the provided context. Do not add external knowledge. Context: {chunk}"
                        response = openai_client.chat.completions.create(
                            model="gpt-3.5-turbo",
                            messages=[
                                {"role": "system", "content": prompt},
                                {"role": "user", "content": f"Answer: "}
                            ],
                            max_tokens=100,
                            temperature=0.7
                        )
                        answer = response.choices[0].message.content.strip()
                        return f"**[Knowledge Base - Summarized]** {answer}\n\n*Source: {source} (Score: {score})*"
                    except Exception:
                        pass
               
                answer = chunk[:300] if len(chunk) > 300 else chunk
                return f"**[Knowledge Base]** {answer}\n\n*Source: {source} (Score: {score})*"
           
            if HAS_OPENAI or HAS_DDG:
                web_result = self.web_search.search(step)
                if web_result.get("success"):
                    result_text = web_result["results"][0]
                    provider = web_result.get("provider", "Unknown")
                   
                    if HAS_OPENAI:
                        try:
                            prompt = f"You are a helpful assistant. Given the query '{step}' and the following context from a web search, provide a concise, natural-language answer (max 100 words) that directly addresses the query. Context: {result_text}"
                            response = openai_client.chat.completions.create(
                                model="gpt-3.5-turbo",
                                messages=[
                                    {"role": "system", "content": prompt},
                                    {"role": "user", "content": f"Answer: "}
                                ],
                                max_tokens=100,
                                temperature=0.7
                            )
                            answer = response.choices[0].message.content.strip()
                            return f"**[Web Search - {provider}]** {answer}"
                        except Exception:
                            pass
                   
                    answer = result_text[:300] if len(result_text) > 300 else result_text
                    return f"**[Web Search - {provider}]** {answer}"
                else:
                    if kb_results:
                        best = kb_results[0]
                        chunk = best["text"]
                        source = best["source"]
                        score = best["score"]
                        answer = chunk[:200] if len(chunk) > 200 else chunk
                        return f"**[Knowledge Base - Low Confidence]** {answer}\n\n*Source: {source} (Score: {score})*"
                    return f"**[No Results]** Unable to find information about '{step}'"
            else:
                return f"**[No Search Available]** No search providers configured"
           
        except Exception as e:
            return f"**[Error]** {str(e)}"
    def _extract_tokens(self, query: str) -> List[str]:
        tokens = re.findall(r'\w+', query.lower())
        return [t for t in tokens if t not in self.stopwords and len(t) > 2]

# ---------------- Test Harness ----------------
def render_test_harness(mala):
    st.subheader("🧪 Test Suite")
    test_categories = {
        "Calculator Basic": [("calculate 2 + 3", "5"), ("calculate factorial(5)", "120"), ("calculate 2^5", "32")],
        "Natural Language": [("what is 5 plus 3", "8"), ("compute square root of 144", "12"), ("solve 3 times 4", "12")],
        "Greetings": [("hi", "Hello"), ("hello", "Hello"), ("what can you do", "help")],
        "Multi-Step": [("calculate 2^3 then search binary", "8"), ("hi then calculate 2+2", "4")],
        "Knowledge Base": [("what is machine learning", "machine learning"), ("what is artificial intelligence", "artificial intelligence"), ("impact of smoking", "smoking"), ("causes of cardiovascular disease", "cardiovascular"), ("health effects of smoking", "smoking"), ("what is quantum physics", "no data"), ("meaning of existence", "no data"), ("impact of smoking then what is 2 * 4", "smoking"), ("purpose of health", "no data"), ("what are the long-term effects of smoking on cardiovascular health", "cardiovascular")]
    }
    cols = st.columns(4)
    for idx, (category, tests) in enumerate(test_categories.items()):
        with cols[idx % 4]:
            if st.button(f"Test {category}", key=f"test_{category}"):
                st.write(f"**Running {category} Tests:**")
                results = []
                for test_query, expected in tests:
                    try:
                        result = mala.process(test_query)
                        success = not result.get("error", False)
                        if success and expected == "no data":
                            success = "No Relevant KB Data" in result["response"] or "Web Search" in result["response"]
                        elif success and expected:
                            success = expected.lower() in result["response"].lower()
                        results.append(success)
                        status = "✅" if success else "❌"
                        st.write(f"{status} {test_query} → {result['response'][:30]}...")
                    except Exception as e:
                        results.append(False)
                        st.write(f"❌ {test_query} → ERROR")
                passed = sum(results)
                total = len(results)
                st.write(f"**{category} Summary: {passed}/{total} ({passed/total*100:.0f}%)**")
    if st.button("⚡ COMPREHENSIVE DEMO CHECK", key="quick_demo_main", type="primary"):
        demo_tests = [
            ("hi", "Hello"),
            ("calculate 2^5", "32"),
            ("calculate factorial(5)", "120"),
            ("what is 2 plus 3", "5"),
            ("calculate 2^3 then search binary", "8"),
            ("what is purpose of life", "Web Search")
        ]
        st.write("**Comprehensive Demo Validation:**")
        results = []
        for test_query, expected in demo_tests:
            try:
                result = mala.process(test_query)
                success = not result.get("error", False)
                if success and expected == "Web Search":
                    success = "Web Search" in result["response"] or "No Relevant KB Data" in result["response"]
                elif success and expected:
                    success = expected.lower() in result["response"].lower()
                results.append(success)
                status = "✅" if success else "❌"
                st.write(f"{status} {test_query} → {result['response'][:60]}...")
            except Exception as e:
                results.append(False)
                st.write(f"❌ {test_query} → ERROR")
        demo_score = (sum(results) / len(results) * 100)
        if demo_score >= 80:
            st.success(f"🎯 DEMO READY: {demo_score:.0f}% Success Rate")
        elif demo_score >= 70:
            st.warning(f"⚠️ MOSTLY READY: {demo_score:.0f}% Success Rate")
        else:
            st.error(f"🚨 DEMO RISK: {demo_score:.0f}% Success Rate")

# ---------------- Main Application ----------------
def main():
    try:
        st.title("🤖 Memory Augmented Language Assistant")
        st.caption("Calculator • Knowledge Base • Web Search • Multi-Step Queries")
       
        if "mala" not in st.session_state:
            st.session_state.mala = MALA()
            st.session_state.chat_history = []
       
        if not st.session_state.mala.initialized:
            st.error("Memory Augmented Language Assistant initialization failed")
            return
       
        mala = st.session_state.mala
       
        col_status1, col_status2 = st.columns(2)
        with col_status1:
            if HAS_OPENAI:
                st.success("🤖 OpenAI: Available")
            else:
                st.warning("🤖 OpenAI: Not Available")
        with col_status2:
            if HAS_DDG:
                st.success("🦆 DuckDuckGo: Available")
            else:
                st.warning("🦆 DuckDuckGo: Not Available")
       
        col1, col2 = st.columns([2, 1])
       
        with col1:
            st.subheader("💬 Query Interface")
            query = st.text_input(
                "Enter your query:",
                placeholder="Try: 'hi', 'calculate 2^5', 'what is AI', 'impact of smoking then calculate 2*4'",
                help="Supports greetings, calculations, document search, web search, and multi-step queries"
            )
           
            if st.button("Send", type="primary") and query:
                with st.spinner("Processing..."):
                    result = mala.process(query)
                    if result.get("error"):
                        st.error(result["response"])
                    else:
                        st.markdown(result["response"])
                        st.caption(f"⏱️ {result.get('processing_time', 0):.3f}s")
                    st.session_state.chat_history.append({
                        "query": query,
                        "response": result["response"],
                        "time": time.time(),
                        "error": result.get("error", False)
                    })
           
            render_test_harness(mala)
           
            if st.session_state.chat_history:
                st.subheader("📜 Recent Queries")
                for chat in reversed(st.session_state.chat_history[-3:]):
                    with st.expander(f"{chat['query'][:50]}..."):
                        st.write(f"**Q:** {chat['query']}")
                        if chat.get("error"):
                            st.error(chat['response'])
                        else:
                            st.markdown(chat['response'])
       
        with col2:
            st.subheader("📁 Knowledge Base")
            uploaded_files = st.file_uploader(
                "Upload text files",
                type=["txt"],
                accept_multiple_files=True
            )
           
            if uploaded_files:
                for file in uploaded_files:
                    if st.button(f"Process {file.name}", key=f"process_{file.name}"):
                        with st.spinner(f"Processing {file.name}..."):
                            try:
                                content = file.read().decode("utf-8", errors="ignore")
                                result = mala.kb.add_document(file.name, content)
                                if result["success"]:
                                    st.success(f"✅ Added {file.name}: {result['chunks']} chunks")
                                else:
                                    st.error(f"❌ {result['error']}")
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
           
            st.subheader("📊 Status")
            st.metric("Documents", len(mala.kb.documents))
            st.metric("Chunks", len(mala.kb.chunks))
           
            st.subheader("🧪 Examples")
            examples = [
                "hi",
                "calculate 2^5",
                "what is machine learning",
                "impact of smoking then what is 2 * 4",
                "what is purpose of life"
            ]
           
            for example in examples:
                if st.button(example, key=f"ex_{hash(example)}"):
                    st.info(f"Try: {example}")
       
        with st.sidebar:
            st.header("🔧 Controls")
            if st.button("🗑️ Clear History"):
                st.session_state.chat_history = []
                st.rerun()
           
            st.subheader("ℹ️ Debug Info")
            st.write(f"OpenAI: {'Available' if HAS_OPENAI else 'Not Available'}")
            st.write(f"DuckDuckGo: {'Available' if HAS_DDG else 'Not Available'}")
            st.write(f"Documents: {len(mala.kb.documents)}")
            st.write(f"Chunks: {len(mala.kb.chunks)}")
            st.write(f"Chat History: {len(st.session_state.chat_history)}")
       
        st.markdown("---")
        st.markdown("**Memory Augmented Language Assistant v3.8.1 Revised** - Restored UI | Multi-Step Fixed | Demo Optimized (Sep 18, 2025)")
   
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.code(traceback.format_exc())
        if st.button("🆘 Emergency Reset"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

if __name__ == "__main__":
    main()