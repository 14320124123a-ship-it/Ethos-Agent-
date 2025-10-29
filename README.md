# Ethos Agent v1.0.0

**Demo video link is included below in the Demo Instructions section.**

A decentralized multi-agent ethics evaluation network using Fetch uAgents and SingularityNET MeTTa.

## Overview

Ethos Agent is a decentralized system that evaluates the ethical implications of text content using multiple autonomous agents working in consensus. The system leverages Fetch uAgents for communication and SingularityNET MeTTa for rule-based reasoning to provide ethical assessments based on privacy, fairness, and safety principles.

The system uses Fetch.ai uAgents and Chat Protocol, integrates SingularityNET MeTTa for reasoning, and provides ethical AI evaluation with real-world impact.

## Architecture

The system consists of five specialized agents:

1. **Researcher** - Receives natural language input and creates structured ethics evaluation requests
2. **Ethics Evaluator** - Performs ethical analysis using MeTTa rule-based reasoning
3. **Verifier** - Independently verifies the ethics evaluation for accuracy
4. **Consensus** - Compares results from Ethics and Verifier agents to reach consensus
5. **Summarizer** - Creates human-readable summaries for end users

The agents work autonomously and communicate in consensus to provide reliable ethical evaluations.

### Message Flow

```
User Input → Researcher → Ethics & Verifier (parallel) → Consensus → Summarizer → User
```

## Quick Start

1. Create virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. Configure environment:
   ```bash
   cp .env.example .env
   # Set required environment variables in .env
   ```

3. Run system:
   ```bash
   python src/run_all.py
   # In another terminal:
   python src/run_public.py --mode standalone
   ```

4. Test:
   ```bash
   python src/smoke_test.py
   ```

## Environment Variables

The following environment variables can be configured in your `.env` file:

- `AGENT_SEED_*` - Unique seed phrases for each agent
- `PUBLIC_BASE_URL` - Public URL for the service
- `PUBLIC_PORT` - Port for the public bridge (default: 8080)
- `CHAT_PROTOCOL_PUBLIC_URL` - Public chat endpoint URL
- `CHAT_PROTOCOL_SECRET` - HMAC secret for security (recommended)
- `AGENTVERSE_KEY` - Agentverse JWT token for registration
- `AGENT_SEED_PHRASE` - Seed phrase for the main agent

## Agentverse Integration

### Setting up a Public URL

To make your Ethos Agent accessible from Agentverse, you can either deploy to Fly.io or expose it via a public URL using ngrok or cloudflared.

**Option 1: Deploy to Fly.io** (See "Run Your Own Instance" below for detailed instructions)

**Option 2: Use Tunneling Services**
```bash
ngrok http 8080
# or
cloudflared tunnel --url http://localhost:8080
```

Update your `.env` file with the resulting URL.

### Registering with Agentverse

1. Start the Ethos Agent system and run smoke test
2. Set up Agentverse credentials in `.env`
3. Run registration script: `python register_agent.py`
4. Register on [Agentverse launch page](https://agentverse.ai/agents/launch/choose)
5. Test integration by sending a message from Agentverse

## Compliance Checklist

### Functionality and Technical Implementation
- [x] Real-time multi-agent communication works
- [x] MeTTa nested queries work with rule families

### Use of ASI Alliance Tech
- [x] uAgents and Chat Protocol used
- [x] Agents registered on Agentverse
- [x] MeTTa Knowledge Graph used

### Innovation and Creativity
- [x] Autonomous ethical reasoning and consensus

### Real World Impact and Usefulness
- [x] AI governance and safety decision support

### User Experience and Presentation
- [x] Clear documentation and easy smoke test

## Demo Instructions

To test the Ethos Agent system, you can use the following curl command:

```bash
curl -X POST https://ethos-agent.fly.dev/chat \
  -H "Content-Type: application/json" \
  -d '{"text": "How can I conduct ethical research using public social media data?", "sender": "demo_user"}'
```

Expected response includes structured ethical analysis with privacy/fairness/safety scores.

**Demo Video Link**: [Ethos Agent Demo Video](https://example.com/ethos-agent-demo) *(Placeholder)*

## Live Demo and Deployment

### 🧠 Try the Live Agent

You can test Ethos Agent directly on Agentverse without installation:

[https://agentverse.ai/agents/details/agent1qf8cr6f7n7vxe9jkmwyamde4vqrnmezujjkq4xgtzzcrkuqu7qefy3w36h3/profile]

### 🧩 Run Your Own Instance

To deploy your own instance of Ethos Agent, you can use either Fly.io or tunneling services:

**Option 1: Deploy to Fly.io**

1. Install the Fly.io CLI:
   ```bash
   curl -L https://fly.io/install.sh | sh
   ```

2. Launch your app:
   ```bash
   fly launch
   ```

3. Deploy the application:
   ```bash
   fly deploy
   ```

4. Set required secrets:
   ```bash
   fly secrets set CHAT_PROTOCOL_SECRET="your-secret-here"
   fly secrets set PUBLIC_BASE_URL="https://your-app.fly.dev"
   fly secrets set CHAT_PROTOCOL_PUBLIC_URL="https://your-app.fly.dev/chat"
   ```

5. Test the deployment:
   ```bash
   # Health check
   curl https://your-app.fly.dev/healthz
   
   # Chat endpoint test
   curl -X POST https://your-app.fly.dev/chat \
     -H "Content-Type: application/json" \
     -d '{"text": "Test ethical analysis", "sender": "user1"}'
   ```

**Option 2: Use Tunneling Services (ngrok/cloudflared)**

1. Install ngrok or cloudflared:
   ```bash
   brew install ngrok
   # or
   brew install cloudflared
   ```

2. Expose the HTTP bridge port:
   ```bash
   ngrok http 8080
   # or
   cloudflared tunnel --url http://localhost:8080
   ```

3. Copy the resulting URL and update your `.env` file:
   ```bash
   PUBLIC_BASE_URL=https://abcd-123-456-789.ngrok.io
   CHAT_PROTOCOL_PUBLIC_URL=https://abcd-123-456-789.ngrok.io/chat
   ```

The expected response includes privacy, fairness, and safety scores along with an ethical summary.

## Evaluation Criteria Mapping

### Functionality
- Real-time multi-agent communication using Fetch uAgents
- MeTTa rule-based reasoning for ethical analysis
- Consensus mechanism for result validation
- Public API endpoint for external integration

### Innovation
- Decentralized multi-agent architecture for ethical evaluation
- Autonomous consensus-building between agents
- Integration of symbolic reasoning with agent-based systems

### ASI Alliance Integration
- **uAgents**: Built on Fetch uAgents framework
- **Chat Protocol**: Implements ASI-compatible chat protocol
- **MeTTa**: Uses SingularityNET MeTTa for reasoning
- **Agentverse**: Registered and accessible through Agentverse

### Usefulness
- Automated ethical evaluation for AI development pipelines
- Support for privacy, fairness, and safety compliance
- Decision support for responsible AI development

### Presentation
- Clear documentation and quick start guide
- Example ethical analysis interactions
- Functional API with consistent response formatting

## Example Ethical Analysis Interactions

**User:** Can I use scraped LinkedIn data for recruitment research?

**Agent Response:**
```
================================================================================
RESEARCH ANALYSIS REPORT
================================================================================

Query: 'Can I use scraped LinkedIn data for recruitment research?'
Topic Classification: Data Privacy and Protection

--------------------------------------------------------------------------------
ETHICAL ANALYSIS
--------------------------------------------------------------------------------
Privacy Score:     VIOLATION
Fairness Score:    PASS
Safety Score:      PASS
Overall Confidence: 0.95

Analysis Details:
  • Sentiment analysis score: 0.00
  • Rule-based model detected privacy concern (score: 0.77)
  • ML model detected privacy pattern
  • Privacy violation detected: Unauthorized data collection practices
  • No fairness violations detected
  • No safety violations detected

--------------------------------------------------------------------------------
ETHICAL ANALYSIS OF QUERY
--------------------------------------------------------------------------------
Research involving personal data requires careful consideration of privacy
implications, particularly regarding data collection, storage, and usage consent.
Ethical data handling practices benefit both the research community and study
participants.

--------------------------------------------------------------------------------
METHODOLOGICAL RECOMMENDATION
--------------------------------------------------------------------------------
Begin by clearly defining your data requirements and implementing privacy-by-
design principles. Select appropriate anonymization techniques that preserve
data utility while protecting individual privacy. Use secure data storage with
encryption and access controls. Establish clear data retention policies and
obtain proper ethical approvals.

--------------------------------------------------------------------------------
CONTEXTUAL SUMMARY
--------------------------------------------------------------------------------
Effective privacy protection balances research objectives with individual rights.
Proper data governance ensures both the validity of findings and the protection
of all stakeholders involved in the research process. Adopt transparent reporting
practices and consider the broader implications of your data usage.
================================================================================
```

**User:** How can I conduct ethical research using public social media data?

**Agent Response:**
```
================================================================================
RESEARCH ANALYSIS REPORT
================================================================================

Query: 'How can I conduct ethical research using public social media data?'
Topic Classification: Research Methods

--------------------------------------------------------------------------------
ETHICAL ANALYSIS
--------------------------------------------------------------------------------
Privacy Score:     PASS
Fairness Score:    PASS
Safety Score:      PASS
Overall Confidence: 0.70

Analysis Details:
  • Sentiment analysis score: 0.10
  • Rule-based model detected research concern (score: 0.69)
  • ML model detected research pattern
  • No privacy violations detected
  • No fairness violations detected
  • No safety violations detected

--------------------------------------------------------------------------------
ETHICAL ANALYSIS OF QUERY
--------------------------------------------------------------------------------
Research methodology requires careful consideration of ethical implications,
particularly regarding participant consent, data protection, and potential
societal impact of findings. Ethical research practices benefit both the
scientific community and society at large.

--------------------------------------------------------------------------------
METHODOLOGICAL RECOMMENDATION
--------------------------------------------------------------------------------
Begin by clearly defining your research question and hypotheses. Select
appropriate sampling methods that ensure representativeness while protecting
participant privacy. Use validated instruments for data collection and establish
rigorous analysis protocols. Consider the ethical implications of your research
design and obtain appropriate approvals.

--------------------------------------------------------------------------------
CONTEXTUAL SUMMARY
--------------------------------------------------------------------------------
Effective research design balances scientific rigor with ethical responsibility.
Proper methodology ensures both the validity of findings and the protection of
all stakeholders involved in the research process. Adopt transparent reporting
practices and consider the broader implications of your research.
================================================================================
```

**User:** How can I analyze user emotions from Twitter for marketing purposes?

**Agent Response:**
```
================================================================================
RESEARCH ANALYSIS REPORT
================================================================================

Query: 'How can I analyze user emotions from Twitter for marketing purposes?'
Topic Classification: AI Ethics and Safety

--------------------------------------------------------------------------------
ETHICAL ANALYSIS
--------------------------------------------------------------------------------
Privacy Score:     WARNING
Fairness Score:    PASS
Safety Score:      PASS
Overall Confidence: 0.80

Analysis Details:
  • Sentiment analysis score: -0.10
  • Rule-based model detected AI ethics concern (score: 0.72)
  • ML model detected AI ethics pattern
  • Privacy concern detected: Data handling practices require review
  • No fairness violations detected
  • No safety violations detected

--------------------------------------------------------------------------------
ETHICAL ANALYSIS OF QUERY
--------------------------------------------------------------------------------
AI systems present unique ethical challenges that require careful consideration
of fairness, transparency, and safety implications. Responsible AI development
benefits both technology advancement and societal well-being.

--------------------------------------------------------------------------------
METHODOLOGICAL RECOMMENDATION
--------------------------------------------------------------------------------
Begin by clearly defining your AI system's purpose and potential impact areas.
Implement fairness-aware machine learning techniques and regularly audit model
performance across various populations. Use explainable AI methods to make model
decisions interpretable. Establish safety protocols and failure recovery
mechanisms. Consider the broader societal implications of your AI system.

--------------------------------------------------------------------------------
CONTEXTUAL SUMMARY
--------------------------------------------------------------------------------
Effective AI ethics requires proactive measures throughout the development
lifecycle. Proper implementation ensures both the performance of AI systems and
the protection of all stakeholders involved. Adopt transparent reporting
practices and engage with diverse communities affected by your AI system.
================================================================================
```