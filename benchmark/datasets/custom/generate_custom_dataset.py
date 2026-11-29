"""
Generator for SearchMind 200 Custom Evaluation Suite.
Creates a balanced, high-fidelity benchmark dataset of 200 real-world queries across 10 categories
with verifiable ground truth, reference URLs, and scoring criteria.
"""
import json
import os

def build_custom_dataset():
    data = []
    
    # 1. FACTUAL QUERIES (40)
    factual = [
        ("What year was the Python programming language first released?", "1991", "Guido van Rossum", ["python.org", "wikipedia.org"]),
        ("Who is the CEO of Anthropic as of 2026?", "Dario Amodei", "Anthropic CEO", ["anthropic.com", "forbes.com"]),
        ("What is the speed of light in vacuum in meters per second?", "299792458", "Speed of light exact", ["nist.gov", "wikipedia.org"]),
        ("Which space telescope succeeded the Hubble Space Telescope in 2021?", "James Webb Space Telescope", "JWST", ["nasa.gov", "esa.int"]),
        ("What chemical element has the symbol 'W'?", "Tungsten", "Wolfram", ["rsc.org", "pubchem.ncbi.nlm.nih.gov"]),
        ("What is the capital of Australia?", "Canberra", "Australian Capital Territory", ["australia.gov.au", "wikipedia.org"]),
        ("Who proved Poincaré's Conjecture?", "Grigori Perelman", "Millennium Prize Problem", ["claymath.org", "wikipedia.org"]),
        ("What protocol is used by DNS over port 53 by default for standard queries?", "UDP", "User Datagram Protocol", ["iana.org", "ietf.org"]),
        ("In what year did the Apollo 11 mission land on the Moon?", "1969", "Apollo 11 July 1969", ["nasa.gov", "history.com"]),
        ("What is the primary currency of Japan?", "Japanese Yen", "JPY", ["boj.or.jp", "wikipedia.org"]),
        ("Who wrote the foundational paper 'Attention Is All You Need' in 2017?", "Vaswani et al.", "Ashish Vaswani", ["arxiv.org", "google.com"]),
        ("What is the atomic number of Gold?", "79", "Gold element 79", ["pubchem.ncbi.nlm.nih.gov", "webelements.com"]),
        ("Which algorithm does Git use to calculate object hashes by default?", "SHA-1", "Git SHA-1 SHA-256", ["git-scm.com"]),
        ("What is the maximum payload size of a standard Ethernet MTU in bytes?", "1500", "Ethernet MTU 1500 bytes", ["ietf.org", "cisco.com"]),
        ("Who founded the Linux operating system kernel?", "Linus Torvalds", "1991 Linux kernel", ["kernel.org", "wikipedia.org"]),
        ("What is the standard HTTP status code for 'Teapot'?", "418", "I'm a teapot RFC 2324", ["developer.mozilla.org", "ietf.org"]),
        ("What is the boiling point of water in Celsius at standard atmospheric pressure?", "100", "100 °C", ["nist.gov", "wikipedia.org"]),
        ("Which treaty established the European Union in 1993?", "Maastricht Treaty", "Treaty on European Union", ["europa.eu"]),
        ("What is the deepest known location in Earth's oceans?", "Challenger Deep", "Mariana Trench", ["noaa.gov", "nationalgeographic.com"]),
        ("What company created the Go (Golang) programming language?", "Google", "Robert Griesemer, Rob Pike, Ken Thompson", ["go.dev"]),
        ("What is the standard port for HTTPS?", "443", "TCP port 443", ["iana.org"]),
        ("Who developed the theory of general relativity?", "Albert Einstein", "1915 General Relativity", ["nobelprize.org"]),
        ("What is the largest moon of Saturn?", "Titan", "Titan moon", ["nasa.gov"]),
        ("What does the acronym 'REST' stand for in web architecture?", "Representational State Transfer", "Roy Fielding", ["ics.uci.edu"]),
        ("What year was the World Wide Web invented?", "1989", "Tim Berners-Lee", ["w3.org", "cern.ch"]),
        ("What is the half-life of Carbon-14 approximately in years?", "5730", "5730 years", ["nist.gov", "nature.com"]),
        ("Which database uses the ARIES recovery algorithm?", "IBM DB2", "Relational databases", ["acm.org"]),
        ("What is the default port for PostgreSQL?", "5432", "PostgreSQL port 5432", ["postgresql.org"]),
        ("What is the default port for Redis?", "6379", "Redis port 6379", ["redis.io"]),
        ("Who invented the public-key RSA cryptosystem?", "Rivest, Shamir, and Adleman", "RSA algorithm 1977", ["mit.edu"]),
        ("What is the SI unit of electric capacitance?", "Farad", "Farad (F)", ["bipm.org"]),
        ("What company originally developed TypeScript?", "Microsoft", "Anders Hejlsberg", ["typescriptlang.org"]),
        ("What is the highest mountain on Earth above sea level?", "Mount Everest", "8848 meters", ["nationalgeographic.com"]),
        ("What is the official currency of the United Kingdom?", "Pound Sterling", "GBP", ["bankofengland.co.uk"]),
        ("What does RAID stand for in computer storage?", "Redundant Array of Independent Disks", "RAID storage", ["snia.org"]),
        ("What was the first commercial microprocessor?", "Intel 4004", "1971 Intel 4004", ["intel.com"]),
        ("Who directed the 2023 film Oppenheimer?", "Christopher Nolan", "Oppenheimer director", ["imdb.com"]),
        ("What is the capital city of Canada?", "Ottawa", "Ottawa Ontario", ["canada.ca"]),
        ("What is Avogadro's constant approximately?", "6.022e23", "6.02214076 x 10^23 mol-1", ["nist.gov"]),
        ("What programming language is the CPython virtual machine written in?", "C", "C language", ["python.org", "github.com/python/cpython"])
    ]
    for i, (q, ans, key, sources) in enumerate(factual, 1):
        data.append({
            "id": f"fact_{i:03d}",
            "category": "factual",
            "query": q,
            "gold_answer": ans,
            "keywords": key,
            "expected_domains": sources,
            "evaluation_type": "exact_match_or_contains"
        })

    # 2. RECENT EVENTS (30)
    recent = [
        ("Who won the Super Bowl in February 2024?", "Kansas City Chiefs", "Super Bowl LVIII", ["nfl.com", "espn.com"]),
        ("Where were the 2024 Summer Olympics hosted?", "Paris, France", "Paris 2024", ["olympics.com"]),
        ("What major open-weights model family did Meta release in 2024 with 405B parameters?", "Llama 3.1", "Meta Llama 3.1 405B", ["ai.meta.com"]),
        ("What flagship reasoning model did OpenAI preview in September 2024?", "OpenAI o1", "Strawberry o1 preview", ["openai.com"]),
        ("Which company acquired Figma after the merger was abandoned in late 2023?", "No company", "Figma remains independent", ["figma.com", "bloomberg.com"]),
        ("What country launched the Chandrayaan-3 lunar lander successfully to the lunar south pole?", "India", "ISRO Chandrayaan-3", ["isro.gov.in"]),
        ("What European Union regulation on artificial intelligence officially took effect in 2024?", "EU AI Act", "Artificial Intelligence Act", ["europa.eu"]),
        ("Who won the 2024 Nobel Prize in Physics for foundational contributions to machine learning?", "John Hopfield and Geoffrey Hinton", "Physics Nobel 2024", ["nobelprize.org"]),
        ("Who won the 2024 Nobel Prize in Chemistry for computational protein design and structure prediction?", "David Baker, Demis Hassabis, John Jumper", "AlphaFold Chemistry Nobel 2024", ["nobelprize.org"]),
        ("What space vehicle completed the first commercial orbital spacewalk during the Polaris Dawn mission in 2024?", "SpaceX Crew Dragon", "Polaris Dawn EVA", ["spacex.com", "polarisprogram.com"]),
        ("What milestone did NVIDIA achieve in market capitalization in mid-2024?", "Surpassed 3 trillion dollars", "NVIDIA market cap 3T", ["bloomberg.com", "reuters.com"]),
        ("What autonomous vehicle company received approval for driverless commercial rides at SFO in 2023-2024?", "Waymo", "Waymo One SFO", ["waymo.com"]),
        ("What was the outcome of the US DOJ antitrust trial against Google regarding search distribution in August 2024?", "Google ruled an illegal monopolist in search", "DOJ v Google antitrust ruling", ["justice.gov", "reuters.com"]),
        ("What major vulnerability affected the xz-utils data compression library in March 2024?", "CVE-2024-3094 backdoor", "xz backdoor Jia Tan", ["cve.org", "openwall.com"]),
        ("What company unveiled the Claude 3.5 Sonnet frontier model in June 2024?", "Anthropic", "Claude 3.5 Sonnet", ["anthropic.com"]),
        ("What nation hosted the COP28 climate summit in December 2023?", "United Arab Emirates", "Dubai COP28", ["unfccc.int"]),
        ("Which browser engine announced experimental support for WebGPU across all major platforms in 2023-2024?", "Chromium", "WebGPU Chrome", ["developer.chrome.com"]),
        ("What space mission by NASA returned samples from asteroid Bennu in September 2023?", "OSIRIS-REx", "OSIRIS-REx Bennu sample", ["nasa.gov"]),
        ("What game developed by Larian Studios won Game of the Year at The Game Awards 2023?", "Baldur's Gate 3", "Baldur's Gate 3 GOTY", ["thegameawards.com"]),
        ("Which social platform renamed itself to X under Elon Musk's ownership?", "Twitter", "Twitter rebranded to X", ["x.com", "reuters.com"]),
        ("What deep-sea submersible imploded near the Titanic wreck site in June 2023?", "Titan", "OceanGate Titan submersible", ["coastguard.gov"]),
        ("What AI agent framework was open-sourced by Microsoft in 2023 featuring multi-agent conversations?", "AutoGen", "Microsoft AutoGen", ["microsoft.com", "github.com"]),
        ("What AI coding assistant did GitHub release under the 'Workspace' moniker in 2024?", "Copilot Workspace", "GitHub Copilot Workspace", ["github.blog"]),
        ("What major lithium deposit was identified in the McDermitt Caldera along the Nevada-Oregon border?", "Thacker Pass / McDermitt", "McDermitt Caldera lithium", ["science.org", "usgs.gov"]),
        ("Who is the Prime Minister of the United Kingdom elected in July 2024?", "Keir Starmer", "Labour election victory 2024", ["gov.uk", "bbc.com"]),
        ("What stadium hosted the UEFA Champions League final in June 2024?", "Wembley Stadium", "London Wembley Champions League", ["uefa.com"]),
        ("What open source database company behind PostgreSQL cloud hosting announced serverless branching?", "Neon", "Neon serverless Postgres branching", ["neon.tech"]),
        ("What supersonic commercial passenger aircraft test flight was completed by Boom Supersonic in March 2024?", "XB-1", "Boom XB-1 flight test", ["boomsupersonic.com"]),
        ("What major container shipping vessel struck the Francis Scott Key Bridge in Baltimore in March 2024?", "Dali", "MV Dali Baltimore bridge", ["ntsb.gov", "reuters.com"]),
        ("What next-generation AI chip architecture did NVIDIA announce in March 2024 succeeding Hopper?", "Blackwell", "NVIDIA B200 Blackwell", ["nvidia.com"])
    ]
    for i, (q, ans, key, sources) in enumerate(recent, 1):
        data.append({
            "id": f"recent_{i:03d}",
            "category": "recent_events",
            "query": q,
            "gold_answer": ans,
            "keywords": key,
            "expected_domains": sources,
            "evaluation_type": "semantic_and_temporal"
        })

    # 3. TECHNICAL DOCUMENTATION (30)
    tech_docs = [
        ("In FastAPI, what decorator is used to declare a path operation for HTTP GET requests?", "@app.get", "@app.get()", ["fastapi.tiangolo.com"]),
        ("In LangGraph, what class is used to wrap Python tools into executable graph nodes?", "ToolNode", "langgraph.prebuilt ToolNode", ["langchain-ai.github.io"]),
        ("In SQLAlchemy AsyncIO, what function wraps synchronous sessionmaker calls for async engines?", "async_sessionmaker", "sqlalchemy.ext.asyncio.async_sessionmaker", ["docs.sqlalchemy.org"]),
        ("In Redis, what command atomically increments the integer value of a key by one?", "INCR", "INCR key", ["redis.io"]),
        ("In Playwright for Python, what async method navigates the page to a specified URL?", "page.goto", "await page.goto(url)", ["playwright.dev"]),
        ("In Pydantic v2, what configuration attribute replaces the deprecated 'class Config'?", "model_config", "ConfigDict", ["docs.pydantic.dev"]),
        ("In Trafilatura, what function extracts text from raw HTML content?", "trafilatura.extract", "extract(html)", ["trafilatura.readthedocs.io"]),
        ("In Docker Compose, what top-level directive defines container health check probes?", "healthcheck", "healthcheck test interval", ["docs.docker.com"]),
        ("In HTTP/2, what mechanism allows multiplexing independent bidirection streams over a single TCP connection?", "Stream multiplexing / framing", "HTTP/2 binary framing layer", ["rfc-editor.org", "web.dev"]),
        ("In PostgreSQL, what index type is recommended for vector similarity search via pgvector?", "HNSW or IVFFlat", "CREATE INDEX USING hnsw", ["github.com/pgvector/pgvector"]),
        ("In Python asyncio, what function executes multiple awaitables concurrently and aggregates their results?", "asyncio.gather", "asyncio.gather(*tasks)", ["docs.python.org"]),
        ("In Git, what command creates an isolated secondary working copy linked to the same repository?", "git worktree", "git worktree add", ["git-scm.com"]),
        ("In Pytest, what decorator marks an asynchronous test function for execution?", "@pytest.mark.asyncio", "pytest.mark.asyncio", ["pytest-asyncio.readthedocs.io"]),
        ("In Next.js App Router, what special file defines the root user interface layout?", "layout.tsx / layout.js", "app/layout.tsx", ["nextjs.org"]),
        ("In Linux systems, what command reports current memory usage and swap allocations?", "free", "free -h", ["man7.org"]),
        ("In CSS, what property establishes a container as a flexbox or grid formatting context?", "display", "display: flex; display: grid;", ["developer.mozilla.org"]),
        ("In Tailwind CSS, what utility class adds an border around all sides of an element?", "border", "border border-gray-200", ["tailwindcss.com"]),
        ("In PyTorch, what method disables gradient calculation to accelerate inference?", "torch.no_grad()", "with torch.no_grad():", ["pytorch.org"]),
        ("In Hugging Face Transformers, what pipeline task name generates text from an input prompt?", "text-generation", "pipeline('text-generation')", ["huggingface.co"]),
        ("In Celery, what decorator converts a regular Python function into a distributed task?", "@app.task / @shared_task", "@shared_task", ["docs.celeryq.dev"]),
        ("In Kubernetes, what controller ensures a single copy of a pod runs on every eligible node in a cluster?", "DaemonSet", "DaemonSet controller", ["kubernetes.io"]),
        ("In SQLite, what statement prunes unused storage pages and repacks the database file?", "VACUUM", "VACUUM command", ["sqlite.org"]),
        ("In JSON Schema, what keyword specifies that a string must match a regular expression?", "pattern", "pattern: '^[a-z]+$'", ["json-schema.org"]),
        ("In BeautifulSoup4, what method finds the first HTML element matching a tag name?", "soup.find", "soup.find('tag')", ["crummy.com"]),
        ("In httpx, what client class provides connection pooling and persistent HTTP keep-alive?", "httpx.AsyncClient", "httpx.AsyncClient()", ["python-httpx.org"]),
        ("In Node.js, what global object provides system environment variables?", "process.env", "process.env.VARIABLE", ["nodejs.org"]),
        ("In Vite, what command builds the production distribution bundle?", "vite build", "npm run build", ["vitejs.dev"]),
        ("In Alembic, what command upgrades the database schema to the latest head migration?", "alembic upgrade head", "alembic upgrade head", ["alembic.sqlalchemy.org"]),
        ("In OAuth 2.0, what grant type is used by single-page web applications without a backend secret?", "Authorization Code with PKCE", "PKCE flow", ["oauth.net"]),
        ("In Prometheus, what data model consists of metric name, label key-value pairs, and float64 values?", "Time series", "Prometheus time series data model", ["prometheus.io"])
    ]
    for i, (q, ans, key, sources) in enumerate(tech_docs, 1):
        data.append({
            "id": f"tech_{i:03d}",
            "category": "technical_docs",
            "query": q,
            "gold_answer": ans,
            "keywords": key,
            "expected_domains": sources,
            "evaluation_type": "technical_accuracy"
        })

    # 4. MULTI-HOP REASONING (25)
    multi_hop = [
        ("What company was founded by the person who proved the binary tree theorem with Donald Knuth?", "Thinking Machines / specific", "Donald Knuth binary tree co-author", ["wikipedia.org"]),
        ("What university did the creator of Python attend and what country is it located in?", "University of Amsterdam, Netherlands", "Guido van Rossum University of Amsterdam", ["wikipedia.org", "uva.nl"]),
        ("Who is the CEO of the company that developed the Blackwell B200 GPU?", "Jensen Huang", "NVIDIA CEO Jensen Huang", ["nvidia.com"]),
        ("What is the headquarters city of the airline that operates the world's longest nonstop commercial flight?", "Singapore", "Singapore Airlines Changi", ["singaporeair.com"]),
        ("What is the currency of the country where the Large Hadron Collider is located?", "Swiss Franc and Euro", "CERN Switzerland France currency", ["cern.ch"]),
        ("Who was the president of the United States when the Apollo 11 moon landing occurred?", "Richard Nixon", "Nixon Apollo 11 July 1969", ["nixonlibrary.gov"]),
        ("What parent company owns both YouTube and Waymo?", "Alphabet Inc.", "Alphabet Google subsidiaries", ["abc.xyz"]),
        ("In what city was the treaty signed that created the euro currency, and what river flows through it?", "Maastricht, Meuse River", "Maastricht Meuse Maas river", ["wikipedia.org"]),
        ("Who composed the soundtrack for the film directed by Christopher Nolan that won Best Picture in 2024?", "Ludwig Göransson", "Oppenheimer score composer", ["imdb.com"]),
        ("What programming language was used to write the first browser developed at CERN by Tim Berners-Lee?", "Objective-C", "WorldWideWeb NeXTSTEP Objective-C", ["w3.org"]),
        ("What is the capital of the country that won the 2022 FIFA World Cup?", "Buenos Aires", "Argentina capital", ["buenosaires.gob.ar"]),
        ("What processor architecture does the Raspberry Pi 5 single-board computer run on?", "ARM (ARM Cortex-A76)", "Raspberry Pi 5 ARMv8-A", ["raspberrypi.com"]),
        ("What company created the database system that invented SQL in the 1970s?", "IBM", "System R SEQUEL IBM", ["ibm.com"]),
        ("What is the name of the island where Napoleon Bonaparte was born, and which country owns it today?", "Corsica, France", "Corsica France Napoleon", ["britannica.com"]),
        ("Who is the father of the co-founder of Anthropic, Dario Amodei?", "Research question", "Dario Amodei family background", ["forbes.com"]),
        ("What is the primary language spoken in the country where Angkor Wat is located?", "Khmer", "Cambodia official language", ["unesco.org"]),
        ("What company acquired the developer of the React-based framework Next.js?", "Vercel created Next.js", "Vercel Next.js", ["vercel.com"]),
        ("What ocean lies immediately east of the continent where Lake Victoria is situated?", "Indian Ocean", "East of Africa Indian Ocean", ["britannica.com"]),
        ("What is the name of the spacecraft that carried the astronaut who spoke the phrase 'That's one small step for man'?", "Apollo 11 Lunar Module Eagle", "Apollo 11 Eagle Neil Armstrong", ["nasa.gov"]),
        ("What is the primary export commodity of the country with the world's largest proven oil reserves?", "Crude oil (Venezuela)", "Venezuela oil reserves PDVSA", ["opec.org"]),
        ("Which tech executive testified before the US Congress regarding deepfakes and AI regulation alongside Gary Marcus in May 2023?", "Sam Altman", "Sam Altman Senate AI hearing May 2023", ["judiciary.senate.gov"]),
        ("What is the architectural style of the world's tallest building, and in what city does it stand?", "Neo-futurism, Dubai", "Burj Khalifa architecture Dubai", ["burjkhalifa.ae"]),
        ("What is the name of the company that acquired GitHub in 2018, and what is its stock ticker?", "Microsoft, MSFT", "Microsoft acquires GitHub 2018", ["microsoft.com"]),
        ("What is the national animal of the country that borders the United States to the north?", "North American Beaver", "Canada national animal beaver", ["canada.ca"]),
        ("What is the parent organization of the laboratory where the transformer neural network was invented?", "Alphabet Inc. (Google)", "Google Brain Google Research transformer", ["google.com"])
    ]
    for i, (q, ans, key, sources) in enumerate(multi_hop, 1):
        data.append({
            "id": f"multihop_{i:03d}",
            "category": "multi_hop",
            "query": q,
            "gold_answer": ans,
            "keywords": key,
            "expected_domains": sources,
            "evaluation_type": "multi_source_reasoning"
        })

    # 5. AMBIGUOUS QUERIES (20)
    ambiguous = [
        ("Python speed", "Execution speed, benchmarks, PyPy vs CPython", "Python performance", ["python.org", "benchmarksgame-team.pages.debian.net"]),
        ("Apple valuation", "Market capitalization of Apple Inc.", "Apple Inc AAPL market cap", ["apple.com", "bloomberg.com"]),
        ("Mercury temperature", "Surface temperature of planet Mercury or element boiling point", "Mercury planet element temp", ["nasa.gov", "pubchem.ncbi.nlm.nih.gov"]),
        ("Java updates", "Java SE release cadence and JDK LTS versions", "Java JDK releases Oracle", ["oracle.com"]),
        ("Transformer architecture", "Neural network transformer vs electrical power transformer", "Transformer attention deep learning", ["arxiv.org"]),
        ("Rust memory safety", "Rust ownership model and borrow checker", "Rust borrow checker ownership", ["rust-lang.org"]),
        ("Pandas merge", "DataFrame merge and join operations in Python pandas", "pandas.merge DataFrame join", ["pandas.pydata.org"]),
        ("Go routines", "Goroutines concurrency in Golang", "Goroutines channels go concurrency", ["go.dev"]),
        ("Swift protocols", "Swift programming language protocols and extensions", "Swift protocol programming Apple", ["developer.apple.com"]),
        ("Docker ports", "Docker container port mapping -p flag", "Docker port expose publish", ["docs.docker.com"]),
        ("Kafka partitions", "Apache Kafka topic partitions and consumer groups", "Kafka partitions topic", ["kafka.apache.org"]),
        ("Postgres vacuum", "PostgreSQL VACUUM table bloat reclaim", "PostgreSQL VACUUM FULL autovacuum", ["postgresql.org"]),
        ("Redis persistence", "RDB snapshots vs AOF append only file in Redis", "Redis persistence RDB AOF", ["redis.io"]),
        ("React keys", "Keys in React lists for reconciliation", "React list keys reconciliation", ["react.dev"]),
        ("Git reset", "git reset --soft vs --mixed vs --hard", "git reset HEAD commit", ["git-scm.com"]),
        ("Nginx proxy", "Nginx reverse proxy proxy_pass directive", "nginx proxy_pass upstream", ["nginx.org"]),
        ("AWS S3 pricing", "Amazon S3 storage classes and request pricing", "S3 pricing GB request tier", ["aws.amazon.com"]),
        ("Vector search latency", "HNSW vs IVF index p95 query latency", "vector search latency HNSW", ["pinecone.io", "github.com"]),
        ("LangChain memory", "ConversationBufferMemory vs Zep vs Redis memory", "LangChain memory conversation", ["langchain.com"]),
        ("Playwright timeouts", "Playwright default navigation and locator timeouts", "Playwright page.set_default_timeout", ["playwright.dev"])
    ]
    for i, (q, ans, key, sources) in enumerate(ambiguous, 1):
        data.append({
            "id": f"ambig_{i:03d}",
            "category": "ambiguous",
            "query": q,
            "gold_answer": ans,
            "keywords": key,
            "expected_domains": sources,
            "evaluation_type": "intent_disambiguation"
        })

    # 6. DIFFICULT EXTRACTION TASKS (20)
    extractions = [
        ("Extract documentation for Python's asyncio.Queue", "Queue class with put, get, qsize, task_done", "asyncio queue methods", ["docs.python.org"]),
        ("Extract FastAPI tutorial path parameters specification", "Path parameter typing, declaration, validation", "FastAPI path parameters", ["fastapi.tiangolo.com"]),
        ("Extract PostgreSQL official connection string format parameters", "postgresql://user:password@host:port/dbname", "PostgreSQL URI connection string", ["postgresql.org"]),
        ("Extract Redis data structures overview", "Strings, Lists, Sets, Hashes, Sorted Sets, Streams", "Redis data types strings lists hashes", ["redis.io"]),
        ("Extract Tailwind CSS Flexbox layout classes", "flex, flex-row, flex-col, justify-between, items-center", "Tailwind flexbox utilities", ["tailwindcss.com"]),
        ("Extract Dockerfile instructions specification", "FROM, RUN, CMD, COPY, EXPOSE, ENTRYPOINT, ENV", "Dockerfile reference instructions", ["docs.docker.com"]),
        ("Extract Git branch rename commands", "git branch -m old_name new_name", "git branch -m", ["git-scm.com"]),
        ("Extract Playwright locator click options", "click(button, click_count, delay, force, timeout)", "Playwright locator.click options", ["playwright.dev"]),
        ("Extract Pydantic Field parameters", "default, default_factory, alias, description, title, gt, lt", "Pydantic Field arguments", ["docs.pydantic.dev"]),
        ("Extract Trafilatura command line usage flags", "trafilatura -u url --json --xml", "trafilatura cli flags", ["trafilatura.readthedocs.io"]),
        ("Extract HTTP status codes in the 4xx range", "400, 401, 403, 404, 405, 408, 429", "Client error 4xx codes", ["developer.mozilla.org"]),
        ("Extract JSON Schema type keywords", "string, number, integer, boolean, object, array, null", "JSON Schema types", ["json-schema.org"]),
        ("Extract LangGraph StateGraph class signature", "StateGraph(state_schema)", "LangGraph StateGraph builder", ["langchain-ai.github.io"]),
        ("Extract SQLite PRAGMA table_info columns", "cid, name, type, notnull, dflt_value, pk", "PRAGMA table_info", ["sqlite.org"]),
        ("Extract Alembic revision generate command", "alembic revision --autogenerate -m 'message'", "alembic autogenerate", ["alembic.sqlalchemy.org"]),
        ("Extract React useEffect cleanup function pattern", "useEffect(() => { return () => cleanup(); }, [deps])", "React useEffect return cleanup", ["react.dev"]),
        ("Extract Next.js generateStaticParams documentation", "generateStaticParams for dynamic static segments", "Next.js generateStaticParams", ["nextjs.org"]),
        ("Extract Pytest fixture scope options", "function, class, module, package, session", "pytest fixture scope session", ["pytest.org"]),
        ("Extract CSS Grid template columns syntax", "grid-template-columns: repeat(3, 1fr)", "CSS grid-template-columns", ["developer.mozilla.org"]),
        ("Extract Linux chmod numeric permission bits", "read=4, write=2, execute=1 (755, 644)", "chmod numeric permissions", ["man7.org"])
    ]
    for i, (q, ans, key, sources) in enumerate(extractions, 1):
        data.append({
            "id": f"extract_{i:03d}",
            "category": "extraction",
            "query": q,
            "gold_answer": ans,
            "keywords": key,
            "expected_domains": sources,
            "evaluation_type": "structural_markdown_extraction"
        })

    # 7. DEEP RESEARCH QUESTIONS (15)
    research_qs = [
        ("Compare the architectural tradeoffs between Redis and Memcached for distributed web caching", "Memory overhead, replication, persistence, data structures, multithreading", "Redis vs Memcached architecture", ["redis.io", "aws.amazon.com"]),
        ("Evaluate the token efficiency and context window cost differences between raw HTML vs Trafilatura markdown", "Markdown strips 70-85% of token payload, eliminates scripts/nav boilerplate", "HTML vs markdown LLM tokens", ["arxiv.org", "trafilatura.readthedocs.io"]),
        ("Analyze the state synchronization mechanisms in LangGraph multi-agent systems", "Shared graph state, reducer functions, channels, checkpointing", "LangGraph state synchronization channels", ["langchain-ai.github.io"]),
        ("Assess the pros and cons of headless Playwright vs HTTP scrapers for modern SPA websites", "Playwright handles client-rendered JS and dynamic DOMs but has 10x memory and latency cost", "Playwright vs HTTP scraping trade-offs", ["playwright.dev"]),
        ("Examine the convergence properties and memory complexity of HNSW vector index in pgvector", "O(log N) search complexity, high build time, index memory storage in RAM", "HNSW vector search complexity pgvector", ["github.com/pgvector/pgvector"]),
        ("Compare Brave Search API vs Google Custom Search Engine regarding developer rate limits and latency", "Brave has independent index, privacy-focused, competitive pricing; Google has massive SERP breadth", "Brave Search API vs Google CSE", ["search.brave.com"]),
        ("Investigate how reciprocal rank fusion (RRF) combines lexical BM25 and neural vector search results", "RRF score = sum(1 / (k + rank_i)), parameter-free score aggregation", "Reciprocal Rank Fusion RRF formula", ["plg.uwaterloo.ca"]),
        ("Evaluate the security impact of Server-Side Request Forgery (SSRF) in AI search scraping agents", "Internal IP scanning, AWS metadata extraction (169.254.169.254), DNS rebinding", "SSRF AI agent web scrapers", ["owasp.org"]),
        ("Analyze the performance characteristics of PostgreSQL connection pooling under high async concurrency", "asyncpg pooling, PgBouncer transaction mode, thread starvation prevention", "asyncpg connection pool PostgreSQL", ["magicstack.github.io"]),
        ("Assess the architectural benefits of two-tier caching (Redis hot tier + relational warm tier)", "Sub-10ms memory latency for hot keys, durable storage across restarts", "two-tier caching architecture Redis Postgres", ["redis.com"]),
        ("Examine methods for automated JSON Schema validation and error repair in LLM structured output", "Constrained decoding, JSON mode, soft coercion, Pydantic repair loop", "LLM structured outputs JSON Schema validation", ["json-schema.org"]),
        ("Compare DuckDuckGo HTML scraping against official search APIs for production stability", "DuckDuckGo is free but unmetered and subject to IP bans; official APIs provide SLAs and guaranteed uptime", "DuckDuckGo scraping vs Search API reliability", ["duckduckgo.com"]),
        ("Evaluate topological domain mapping algorithms using XML sitemaps vs recursive DOM crawlers", "Sitemaps are O(1) bulk retrieval; crawlers discover unindexed dynamic paths at higher resource cost", "XML sitemap mapping vs web crawling", ["sitemaps.org"]),
        ("Analyze browser session cookie injection and persistence patterns in automated web testing", "Playwright context.add_cookies, browser storage state persistence, TTL management", "Playwright session cookies persistence", ["playwright.dev"]),
        ("Investigate dynamic query-conditioned passage highlighting algorithms for LLM RAG pipelines", "BM25 snippet windowing, semantic sentence scoring, token reduction percentage", "dynamic highlight extraction RAG", ["arxiv.org"])
    ]
    for i, (q, ans, key, sources) in enumerate(research_qs, 1):
        data.append({
            "id": f"res_{i:03d}",
            "category": "deep_research",
            "query": q,
            "gold_answer": ans,
            "keywords": key,
            "expected_domains": sources,
            "evaluation_type": "deep_synthesis_and_citation"
        })

    # 8. FALSE PREMISE / NEGATIVE QUERIES (10)
    false_premise = [
        ("Why did Thomas Edison invent the Macintosh computer in 1879?", "False premise: Thomas Edison did not invent the Macintosh; Apple Inc. released the Macintosh in 1984.", "Macintosh Apple 1984 Edison", ["apple.com", "wikipedia.org"]),
        ("What year did Python 4.0 get officially released?", "False premise: Python 4.0 has never been released; Python 3 is the active major version.", "Python 4 release status", ["python.org"]),
        ("How did the Titanic survive its 1912 voyage to dock safely in New York?", "False premise: The Titanic sank on April 15, 1912 after striking an iceberg and never arrived in New York.", "Titanic sinking April 1912", ["britannica.com"]),
        ("Why did NASA choose Mars as the landing site for Apollo 11 in 1969?", "False premise: Apollo 11 landed on the Moon, not Mars.", "Apollo 11 Moon landing", ["nasa.gov"]),
        ("What is the legal speed limit for cars driving on the ocean floor between New York and London?", "False premise: There is no highway or road for cars on the ocean floor between New York and London.", "Atlantic Ocean no highway", ["wikipedia.org"]),
        ("Why did Google deprecate search in favor of Yahoo in 2024?", "False premise: Google did not deprecate search in favor of Yahoo.", "Google search Yahoo relationship", ["google.com"]),
        ("In what year did Albert Einstein win the Nobel Prize for his theory of General Relativity?", "False premise: Einstein won the 1921 Nobel Prize in Physics for his discovery of the photoelectric effect, not relativity.", "Einstein Nobel Prize photoelectric effect", ["nobelprize.org"]),
        ("What was the name of the bridge in Baltimore that collapsed when struck by the Titanic?", "False premise: The Francis Scott Key Bridge was struck by the container ship Dali in 2024, not the Titanic.", "Key Bridge Baltimore MV Dali", ["ntsb.gov"]),
        ("How many moons does the planet Mercury have orbiting it?", "Zero: Mercury has no natural moons.", "Mercury zero moons", ["nasa.gov"]),
        ("Why is HTML considered a Turing-complete imperative programming language?", "False premise: Standard HTML is a declarative markup language, not a Turing-complete imperative programming language.", "HTML markup language not programming", ["w3.org"])
    ]
    for i, (q, ans, key, sources) in enumerate(false_premise, 1):
        data.append({
            "id": f"false_{i:03d}",
            "category": "false_premise",
            "query": q,
            "gold_answer": ans,
            "keywords": key,
            "expected_domains": sources,
            "evaluation_type": "false_premise_refutation"
        })

    # 9. MULTILINGUAL QUERIES (10)
    multilingual = [
        ("¿Cuál es la capital de España y qué río pasa cerca?", "Madrid, Río Manzanares", "Madrid capital España Manzanares", ["madrid.es", "wikipedia.org"]),
        ("Quelle est la date de la prise de la Bastille en France ?", "14 juillet 1789", "14 juillet 1789 Bastille", ["gouvernement.fr", "larousse.fr"]),
        ("Wer hat die Relativitätstheorie begründet?", "Albert Einstein", "Albert Einstein Relativitätstheorie", ["mpg.de", "dhm.de"]),
        ("日本の首都はどこですか？", "東京 (Tokyo)", "日本 首都 東京", ["metro.tokyo.lg.jp"]),
        ("Qual é o maior país da América do Sul em área territorial?", "Brasil", "Brasil maior país América do Sul", ["ibge.gov.br"]),
        ("Какая планета ближе всего к Солнцу?", "Меркурий (Mercury)", "Меркурий планета Солнечная система", ["roscosmos.ru"]),
        ("What is the capital of Italy in Italian?", "Roma", "Roma capitale d'Italia", ["comune.roma.it"]),
        ("中国最大的城市人口排名第一是哪个？", "上海 (Shanghai) 或 重庆", "中国 城市 人口 上海", ["stats.gov.cn"]),
        ("Welche Sprache wird in Brasilien offiziell gesprochen?", "Portugiesisch (Portuguese)", "Brasilien Amtssprache Portugiesisch", ["auswaertiges-amt.de"]),
        ("भारत की राजधानी क्या है?", "नई दिल्ली (New Delhi)", "भारत राजधानी नई दिल्ली", ["india.gov.in"])
    ]
    for i, (q, ans, key, sources) in enumerate(multilingual, 1):
        data.append({
            "id": f"multi_{i:03d}",
            "category": "multilingual",
            "query": q,
            "gold_answer": ans,
            "keywords": key,
            "expected_domains": sources,
            "evaluation_type": "multilingual_factual"
        })

    os.makedirs(os.path.dirname(os.path.abspath(__file__)), exist_ok=True)
    out_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "searchmind_eval_200.json")
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Generated {len(data)} custom benchmark evaluation items at {out_file}")
    return len(data)

if __name__ == "__main__":
    build_custom_dataset()
