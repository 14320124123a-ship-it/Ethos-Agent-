# Agentverse Agent Setup Instructions

This document provides instructions for setting up the Ethos Agent in Agentverse.

## Prerequisites

1. An Agentverse account
2. Access to your Ethos Agent deployment (running on Fly.io)
3. Your Ethos Agent's `CHAT_PROTOCOL_SECRET` from the `.env` file (already pre-configured)

## Setup Steps

### 1. Create a New Agent in Agentverse

1. Log in to your Agentverse dashboard
2. Navigate to the "Agents" section
3. Click "Create New Agent"
4. Choose "Custom Agent"

### 2. Configure the Agent

The agent is already pre-configured with your Ethos Agent settings. You only need to:

1. **Copy the code** from `final_agentverse_agent.py` 
2. **Optionally customize** the `AGENT_SEED` for additional security (line 46)

#### Pre-configured Values:

1. **CHAT_PROTOCOL_SECRET**: 
   - Already set to your Ethos Agent's secret from `.env`
   - Value: `4af086a16699d8b1d0d8f581102e5e0d0df48c60165ad4e757ad073010b5560b`

2. **AGENT_SEED**:
   - Pre-set to: `ethos_agent_unique_seed_2025`
   - You can customize this for additional security

3. **ETHOS_AGENT_URL**:
   - Pre-set to: `https://ethos-agent.fly.dev`
   - This points to your deployed Ethos Agent

### 3. Environment Variables

In Agentverse, you typically don't need to set additional environment variables since everything is pre-configured in the code.

### 4. Test the Agent

1. Save and deploy your agent
2. Wait for the agent to start (check status in Agentverse)
3. Send a test message like: "What are the ethical considerations in AI development?"
4. You should receive a structured ethical analysis response

## Troubleshooting

### Common Issues:

1. **Authentication Errors**: 
   - Verify that the `CHAT_PROTOCOL_SECRET` is correct
   - Ensure the Ethos Agent is running and accessible

2. **Connection Errors**:
   - Check that `ETHOS_AGENT_URL` is accessible
   - Ensure Fly.io app is not suspended

3. **Agent Not Responding**:
   - Check Agentverse logs for error messages
   - Verify agent is properly deployed and running

### Logs and Debugging:

To debug issues, check:
1. Agentverse agent logs
2. Ethos Agent logs (via `fly logs` command)
3. Network connectivity between Agentverse and your Ethos Agent

## Security Considerations

1. The `CHAT_PROTOCOL_SECRET` is already configured securely
2. Consider customizing the `AGENT_SEED` for additional security
3. Regularly monitor agent usage and logs for suspicious activity
4. The agent uses HTTPS for all communications

## Customization

You can customize the agent's behavior by modifying:
1. The welcome message in the `StartSessionContent` handler
2. Error messages for better user experience
3. The agent name (currently "Ethos Agent")
4. The `AGENT_SEED` for additional security