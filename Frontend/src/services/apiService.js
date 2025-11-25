import axios from 'axios';

const API_URL = 'http://127.0.0.1:5000';

const generateMockResponse = (mode, question) => {
  if (mode === 'solve') {
    return {
      answer: `\n\n*Backend connection failed.*\n`,
      verification: "Verified (Simulated)",
      triplets: [
        ["Query", "contains", "Variables"],
        ["Method", "applies", "Theorem A"],
        ["Result", "yields", "Solution"]
      ],
      context: ["Reference: Standard Algebraic Properties (Cached)"],
      graph_file: null 
    };
  } else if (mode === 'verify_only') {
    return { verification: "Valid (Confidence: 95%) - [Demo]" };
  } else {
    return { 
      answer: `**[DEMO MODE]**\n\nI see you're following up on: "${question}". Backend is offline.`,
      verification: null 
    };
  }
};

export const processQuery = async (payload) => {
  try {
    const res = await axios.post(`${API_URL}/api/process`, payload);
    return { success: true, data: res.data };
  } catch (error) {
    console.warn("Backend failed. Switching to Demo Mode.");
    // Simulate network delay
    await new Promise(r => setTimeout(r, 1000));
    return { 
      success: false, 
      data: generateMockResponse(payload.mode, payload.question) 
    };
  }
};

export const verifyManually = async (payload) => {
    // Reusing the same logic wrapper for verification specific calls
    return processQuery(payload);
};