const path = require('path');
const { loadCampaignData, calculateMetrics, findUnderperformers } = require('./analytics');

// Path to the campaigns CSV file relative to this file
const CSV_PATH = path.join(__dirname, '../data/campaigns.csv');

/**
 * toolDeclarations is an array of function declarations that follow the Gemini API schema format.
 * These declarations are sent directly to the Gemini model in the system prompt / API request configuration
 * so that the model understands what tools/functions are available to it, what they do, and what parameters they accept.
 */
const toolDeclarations = [
  {
    name: 'get_campaign_metrics',
    description: 'Loads campaign data from campaigns.csv and returns overall performance metrics (spend, revenue, impressions, clicks, conversions, CTR, conversion rate, CAC, and ROAS) for all marketing channels.',
    parameters: {
      type: 'OBJECT',
      properties: {}
    }
  },
  {
    name: 'find_underperforming_channels',
    description: 'Loads campaign data, calculates channel metrics, and returns a list of marketing channel names whose ROAS (Return on Ad Spend) falls below the specified threshold.',
    parameters: {
      type: 'OBJECT',
      properties: {
        roasThreshold: {
          type: 'NUMBER',
          description: 'The ROAS threshold below which a channel is considered underperforming. Defaults to 1.0.'
        }
      }
    }
  }
];

/**
 * Takes a tool name and an arguments object, executes the corresponding tool logic,
 * and returns the result as a JSON-serializable object.
 * 
 * @param {string} toolName - The name of the tool to execute.
 * @param {Object} args - Arguments passed to the tool.
 * @returns {Object|Array} The result of the tool execution.
 * @throws {Error} Throws an error if the toolName is unknown.
 */
function executeTool(toolName, args = {}) {
  // Load data first as both tools require campaigns data
  const data = loadCampaignData(CSV_PATH);

  switch (toolName) {
    case 'get_campaign_metrics': {
      return calculateMetrics(data);
    }
    
    case 'find_underperforming_channels': {
      const roasThreshold = args.roasThreshold !== undefined ? Number(args.roasThreshold) : 1.0;
      const metrics = calculateMetrics(data);
      return findUnderperformers(metrics, roasThreshold);
    }
    
    default: {
      throw new Error(`Unknown tool name: ${toolName}`);
    }
  }
}

module.exports = {
  toolDeclarations,
  executeTool
};
