const fs = require('fs');

/**
 * Helper function to round a number (2 decimal places by default).
 * Returns a number, not a string.
 * @param {number} val - The number to round.
 * @param {number} [places=2] - Decimal places to keep.
 * @returns {number} The rounded number.
 */
function round(val, places = 2) {
  if (isNaN(val) || val === Infinity || val === -Infinity) {
    return 0;
  }
  return Number(val.toFixed(places));
}

/**
 * Loads campaign data from a CSV file.
 * Parses columns: date, channel, spend, impressions, clicks, conversions, revenue.
 * Numeric columns are parsed into numbers.
 * 
 * @param {string} csvPath - Path to the CSV file.
 * @returns {Array<Object>} Array of parsed campaign data row objects.
 */
function loadCampaignData(csvPath) {
  const content = fs.readFileSync(csvPath, 'utf8');
  
  // Split lines and clean them, filter out empty lines
  const lines = content
    .split(/\r?\n/)
    .map(line => line.trim())
    .filter(line => line.length > 0);
  
  if (lines.length === 0) {
    return [];
  }
  
  // Parse header to map columns properly
  const headers = lines[0].split(',').map(h => h.trim());
  const dataRows = lines.slice(1);
  
  return dataRows.map(line => {
    const values = line.split(',').map(v => v.trim());
    const row = {};
    
    headers.forEach((header, index) => {
      const val = values[index];
      
      // Parse numeric columns
      if (['spend', 'impressions', 'clicks', 'conversions', 'revenue'].includes(header)) {
        row[header] = Number(val) || 0;
      } else {
        row[header] = val;
      }
    });
    
    return row;
  });
}

/**
 * Takes an array of campaign row objects and returns an object grouped by channel.
 * Money and ROAS are rounded to 2 decimal places; CTR and conversion rate
 * are fractions rounded to 4 (e.g. 0.0039 is 0.39%).
 * 
 * @param {Array<Object>} rows - Array of campaign row objects.
 * @returns {Object} Summary metrics grouped by channel name.
 */
function calculateMetrics(rows) {
  const grouped = {};
  
  // Group and sum up the values per channel
  rows.forEach(row => {
    const channel = row.channel;
    if (!channel) return;
    
    if (!grouped[channel]) {
      grouped[channel] = {
        totalSpend: 0,
        totalRevenue: 0,
        totalClicks: 0,
        totalImpressions: 0,
        totalConversions: 0
      };
    }
    
    grouped[channel].totalSpend += row.spend || 0;
    grouped[channel].totalRevenue += row.revenue || 0;
    grouped[channel].totalClicks += row.clicks || 0;
    grouped[channel].totalImpressions += row.impressions || 0;
    grouped[channel].totalConversions += row.conversions || 0;
  });
  
  const metrics = {};
  
  // Calculate aggregated ratios and format
  for (const channel in grouped) {
    const data = grouped[channel];
    
    const ctr = data.totalImpressions > 0 ? (data.totalClicks / data.totalImpressions) : 0;
    const conversionRate = data.totalClicks > 0 ? (data.totalConversions / data.totalClicks) : 0;
    const cac = data.totalConversions > 0 ? (data.totalSpend / data.totalConversions) : 0;
    const roas = data.totalSpend > 0 ? (data.totalRevenue / data.totalSpend) : 0;
    
    metrics[channel] = {
      totalSpend: round(data.totalSpend),
      totalRevenue: round(data.totalRevenue),
      totalClicks: data.totalClicks,
      totalImpressions: data.totalImpressions,
      totalConversions: data.totalConversions,
      ctr: round(ctr, 4),
      conversionRate: round(conversionRate, 4),
      cac: round(cac),
      roas: round(roas)
    };
  }
  
  return metrics;
}

/**
 * Returns an array of channel names where the ROAS is below the threshold.
 * 
 * @param {Object} metrics - Metrics object grouped by channel (from calculateMetrics).
 * @param {number} [roasThreshold=1.0] - The threshold ROAS.
 * @returns {Array<string>} Array of underperforming channel names.
 */
function findUnderperformers(metrics, roasThreshold = 1.0) {
  const underperformers = [];
  
  for (const channel in metrics) {
    if (metrics[channel].roas < roasThreshold) {
      underperformers.push(channel);
    }
  }
  
  return underperformers;
}

module.exports = {
  loadCampaignData,
  calculateMetrics,
  findUnderperformers
};
