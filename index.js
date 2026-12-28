#!/usr/bin/env node

const https = require('https');

// Extract query from command line arguments, default to "Google"
const query = process.argv.slice(2).join(' ') || 'Google';
const url = `https://news.google.com/rss/search?q=${encodeURIComponent(query)}&hl=en-US&gl=US&ceid=US:en`;

function fetchNews() {
  console.log(`Fetching latest news for: "${query}"...\n`);
  
  https.get(url, (res) => {
    let data = '';

    res.on('data', (chunk) => {
      data += chunk;
    });

    res.on('end', () => {
      parseAndDisplayNews(data);
    });

  }).on('error', (err) => {
    console.error('Error fetching news:', err.message);
  });
}

function parseAndDisplayNews(xml) {
  // Regex to match <item>...</item> tags
  const itemRegex = /<item>([\s\S]*?)<\/item>/g;
  let match;
  const items = [];

  while ((match = itemRegex.exec(xml)) !== null) {
    const itemContent = match[1];
    
    // Extract fields using regex
    const titleMatch = itemContent.match(/<title>([\s\S]*?)<\/title>/);
    const linkMatch = itemContent.match(/<link>([\s\S]*?)<\/link>/);
    const pubDateMatch = itemContent.match(/<pubDate>([\s\S]*?)<\/pubDate>/);
    const sourceMatch = itemContent.match(/<source[^>]*>([\s\S]*?)<\/source>/);

    if (titleMatch && linkMatch) {
      items.push({
        title: decodeHtmlEntities(titleMatch[1]),
        link: linkMatch[1],
        pubDate: pubDateMatch ? pubDateMatch[1] : 'Unknown Date',
        source: sourceMatch ? decodeHtmlEntities(sourceMatch[1]) : 'Unknown Source'
      });
    }
  }

  if (items.length === 0) {
    console.log('No news found.');
    return;
  }

  console.log(`\x1b[1m\x1b[4m=== LATEST NEWS FOR "${query.toUpperCase()}" ===\x1b[0m\n`);
  items.slice(0, 10).forEach((item, index) => {
    console.log(`${index + 1}. \x1b[1m${item.title}\x1b[22m`);
    console.log(`   Source: ${item.source} | Published: ${item.pubDate}`);
    console.log(`   Link:   \x1b[36m${item.link}\x1b[0m`);
    console.log();
  });
}

function decodeHtmlEntities(str) {
  return str
    .replace(/&amp;/g, '&')
    .replace(/&lt;/g, '<')
    .replace(/&gt;/g, '>')
    .replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'")
    .replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g, '$1') // Handle CDATA
    .trim();
}

fetchNews();
