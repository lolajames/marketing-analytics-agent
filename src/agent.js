require('dotenv').config();
const readline = require('readline');
const { GoogleGenerativeAI } = require('@google/generative-ai');
const { toolDeclarations, executeTool } = require('./tools');

// Check that GEMINI_API_KEY is available
if (!process.env.GEMINI_API_KEY) {
  console.error("Error: GEMINI_API_KEY is not defined in the environment or .env file.");
  process.exit(1);
}

// Initialize the Google Generative AI client using the API key
const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY);

// Define the model and configure it with our tool declarations.
// This informs Gemini about the functions it can request to run.
const model = genAI.getGenerativeModel({
  model: "gemini-2.5-flash",
  tools: [{ functionDeclarations: toolDeclarations }]
});

/**
 * Handles the communication loop with Gemini when it decides to make tool calls.
 * 
 * CORE AGENT LOOP EXPLANATION:
 * 1. The user (or start script) sends a message to Gemini.
 * 2. Gemini determines if it needs additional structured data and responds with one or more 'functionCall' requests.
 * 3. Our local code catches these 'functionCall' requests, executes the actual code using executeTool(),
 *    and gathers the results.
 * 4. We send the execution results back to Gemini in a 'functionResponse' block.
 * 5. Gemini receives the results, processes the data, and either makes more tool calls (re-entering the loop)
 *    or finishes and provides its final natural-language response.
 * 
 * @param {ChatSession} chat - The ongoing Gemini chat session.
 * @param {string|Array} message - The message/prompt to send to the chat session.
 * @returns {Promise<string>} The final text response from Gemini.
 */
async function sendAgentMessage(chat, message) {
  let response = await chat.sendMessage(message);
  let functionCalls = response.response.functionCalls();

  // Loop as long as Gemini requests tool calls
  while (functionCalls && functionCalls.length > 0) {
    const functionResponses = [];

    for (const call of functionCalls) {
      console.log(`[Agent] Tool call requested: ${call.name} with args:`, JSON.stringify(call.args));
      
      try {
        // Execute the tool locally
        const result = executeTool(call.name, call.args);
        console.log(`[Agent] Tool execution successful.`);
        
        // Structure the tool result according to Gemini's expected API format
        functionResponses.push({
          functionResponse: {
            name: call.name,
            response: { result }
          }
        });
      } catch (error) {
        console.error(`[Agent] Error executing tool ${call.name}:`, error.message);
        
        // Send back the error so the model knows the tool execution failed
        functionResponses.push({
          functionResponse: {
            name: call.name,
            response: { error: error.message }
          }
        });
      }
    }

    // Send the tool results back to the model
    response = await chat.sendMessage(functionResponses);
    functionCalls = response.response.functionCalls();
  }

  // Once all tool executions are finished, return the final text answer
  return response.response.text();
}

/**
 * Starts the Marketing Analytics Agent.
 */
async function startAgent() {
  console.log("====================================================");
  console.log("Starting Marketing Analytics Agent...");
  console.log("====================================================\n");

  // Start the chat session to maintain conversation history
  const chat = model.startChat();

  // On startup: request the initial marketing performance report
  console.log("[Agent] Generating startup marketing performance report...");
  const startupPrompt = (
    "Please call get_campaign_metrics and find_underperforming_channels. " +
    "Then write a 4-6 sentence plain-English marketing performance report that does the following:\n" +
    "1. Identify the best and worst performing channels by ROAS.\n" +
    "2. For the worst-performing channel, look at its CTR and conversion rate together to diagnose the root cause:\n" +
    "   - If both CTR and conversion rate are low, the problem is weak ad appeal or poor targeting (people are not interested enough to click).\n" +
    "   - If CTR is reasonable but conversion rate is very low, the problem is post-click (landing page, offer mismatch, checkout friction, or wrong audience for what's being sold).\n" +
    "   - If CTR and conversion rate are both reasonable but ROAS is still low, the problem is cost efficiency (CAC is too high relative to revenue per customer).\n" +
    "3. State the likely root cause explicitly — not just the ROAS number.\n" +
    "4. Give a specific recommendation that matches the diagnosed cause. Do not give a generic 'reallocate budget' statement."
  );

  try {
    const report = await sendAgentMessage(chat, startupPrompt);
    console.log("\n--- STARTUP MARKETING PERFORMANCE REPORT ---");
    console.log(report);
    console.log("--------------------------------------------\n");
  } catch (error) {
    console.error("Error generating startup report:", error.message);
    console.log("Proceeding to interactive CLI anyway...\n");
  }

  // Setup readline interface for interactive CLI
  const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
  });

  const promptUser = () => {
    rl.question("Ask a question (or type 'exit'): ", async (input) => {
      const trimmedInput = input.trim();
      
      if (trimmedInput.toLowerCase() === 'exit') {
        console.log("\nGoodbye!");
        rl.close();
        return;
      }

      if (trimmedInput === '') {
        promptUser();
        return;
      }

      console.log(`\n[Agent] Sending query to Gemini...`);
      try {
        const reply = await sendAgentMessage(chat, trimmedInput);
        console.log(`\n[Gemini]: ${reply}\n`);
      } catch (error) {
        console.error(`\n[Error]: ${error.message}\n`);
      }
      
      promptUser();
    });
  };

  promptUser();
}

startAgent();
