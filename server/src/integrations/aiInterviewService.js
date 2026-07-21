/**
 * AI Interview Service Integration
 *
 * Handles communication with the Python AI microservice (Gradio API on Hugging Face).
 */

import { Client } from "@gradio/client";
import logger from "../utils/logger.js";

const AI_SERVICE_URL = process.env.INTERVIEW_AI_URL || "swayam1603/skillssphere-interview-ai";

let gradioClient = null;

export class AITimeoutError extends Error {
  constructor(message, fallbackData) {
    super(message);
    this.name = 'AITimeoutError';
    this.fallbackData = fallbackData;
  }
}

/**
 * Get or initialize the Gradio client.
 */
const getClient = async () => {
  if (gradioClient) return gradioClient;
  try {
    // If the URL is an HF space URL like https://swayam1603-skillssphere-interview-ai.hf.space, 
    // Gradio client handles it. If it's the HF space name, it handles it too.
    gradioClient = await Client.connect(AI_SERVICE_URL);
    logger.info(`[aiInterviewService] Successfully connected to Gradio API at ${AI_SERVICE_URL}`);
    return gradioClient;
  } catch (error) {
    logger.error(`[aiInterviewService] Failed to connect to Gradio API: ${error.message}`);
    return null;
  }
};

const isServiceAvailable = async () => {
  const client = await getClient();
  return !!client;
};

const mockEvaluate = (transcript, expectedAnswer, expectedConcepts) => {
  const transcriptLower = transcript.toLowerCase();
  const expectedLower = expectedAnswer.toLowerCase();

  const tokenize = (text) => text.split(/[\s,.-]+/).filter((w) => w.length > 2);
  const transTokens = tokenize(transcriptLower);
  const expTokens = tokenize(expectedLower);

  const transSet = new Set(transTokens);
  const expSet = new Set(expTokens);
  let intersection = 0;
  for (const token of expSet) {
    if (transSet.has(token)) intersection++;
  }
  const union = new Set([...transSet, ...expSet]).size;
  
  const jaccardScore = union === 0 ? 0 : (intersection / union) * 100;
  const technical = Math.min(100, Math.round(jaccardScore * 2 + 20));

  const detected = expectedConcepts.filter((c) => {
    const conceptStr = c.replace(/-/g, " ").toLowerCase();
    return transcriptLower.includes(conceptStr);
  });
  const missed = expectedConcepts.filter((c) => !detected.includes(c));
  const relevance = expectedConcepts.length === 0 ? 100 : Math.round(
    (detected.length / expectedConcepts.length) * 100
  );

  const wordCount = transTokens.length;
  let communication = 70;
  if (wordCount < 10) communication = 30;
  else if (wordCount >= 10 && wordCount < 50) communication = 60;
  else if (wordCount >= 50 && wordCount < 250) communication = 90;
  else if (wordCount >= 250) communication = 75;

  const fillers = [
    "um", "uh", "like", "you know", "basically", "actually", "so yeah", 
    "literally", "i mean", "right", "stuff", "things"
  ];
  const fillerCount = fillers.reduce((count, filler) => {
    const regex = new RegExp(`\\b${filler}\\b`, "gi");
    return count + (transcriptLower.match(regex) || []).length;
  }, 0);

  const fillerRatio = wordCount === 0 ? 0 : fillerCount / wordCount;
  communication = Math.max(0, Math.round(communication - (fillerRatio * 100)));

  let speakingSpeed = "normal";
  if (wordCount > 0) {
    if (wordCount < 40) speakingSpeed = "slow";
    else if (wordCount > 180) speakingSpeed = "fast";
  }

  return {
    technical,
    communication,
    relevance,
    concepts: { detected, missed },
    fillerWords: fillerCount,
    speakingSpeed,
    _mock: true,
  };
};

export const transcribeAudio = async (audioBuffer, filename = "audio.webm") => {
  const client = await getClient();
  if (!client) {
    logger.warn("[aiInterviewService] ⚠️ Python AI service is not reachable");
    throw new Error("AI transcription service is not available. Please submit text instead.");
  }
  
  try {
    const audioBlob = new Blob([audioBuffer]);
    const result = await client.predict("/transcribe", { audio_file: audioBlob });
    return result.data[0];
  } catch (err) {
    logger.error(`[aiInterviewService] Transcription failed: ${err.message}`);
    throw err;
  }
};

export const evaluateAnswer = async (transcript, expectedAnswer, expectedConcepts) => {
  const client = await getClient();
  if (!client) {
    logger.warn("[aiInterviewService] ⚠️ Python service unavailable, falling back to mock evaluation");
    return mockEvaluate(transcript, expectedAnswer, expectedConcepts);
  }
  
  try {
    const result = await client.predict("/evaluate", {
      transcript,
      expected_answer: expectedAnswer,
      expected_concepts: expectedConcepts
    });
    return result.data[0];
  } catch (err) {
    logger.warn(`[aiInterviewService] ⚠️ Evaluation failed: ${err.message}. Falling back to mock evaluation`);
    return mockEvaluate(transcript, expectedAnswer, expectedConcepts);
  }
};

export const getLearningRecommendations = async (weak_concepts, topic) => {
  const client = await getClient();
  if (!client) {
     logger.warn("[aiInterviewService] ⚠️ Python service unavailable, returning mock learning recommendations");
     return {
       plan: weak_concepts.map(concept => ({
         concept,
         explanation: "AI service unavailable. Keep practicing this concept.",
         resources: []
       }))
     };
  }
  
  try {
    const result = await client.predict("/recommend-learning", {
      weak_concepts,
      topic
    });
    return result.data[0];
  } catch (err) {
    logger.error(`[aiInterviewService] ⚠️ Learning recommendations failed: ${err.message}`);
    throw new AITimeoutError("AI service failed while generating learning plan", {
        plan: weak_concepts.map(c => ({
          concept: c,
          explanation: `High traffic: AI service took too long. Please review standard documentation for ${c}.`,
          resources: []
        }))
    });
  }
};

export const generateQuestions = async (topic, difficulty, previously_asked_questions = []) => {
  const client = await getClient();
  if (!client) {
    logger.warn("[aiInterviewService] ⚠️ Python service unavailable, cannot dynamically generate questions");
    throw new Error("AI service unavailable for question generation");
  }
  
  try {
    const result = await client.predict("/generate-questions", {
      topic,
      difficulty,
      previously_asked: previously_asked_questions
    });
    return result.data[0];
  } catch (err) {
    logger.error(`[aiInterviewService] ⚠️ Question generation failed: ${err.message}`);
    throw new AITimeoutError("AI service failed while generating questions", {
         questions: [
           {
             questionText: `Can you explain a core concept of ${topic}?`,
             expectedAnswer: "Provide a clear and concise explanation covering the fundamentals.",
             expectedConcepts: [topic.toLowerCase()]
           },
           {
             questionText: `What are some common challenges or best practices when working with ${topic}?`,
             expectedAnswer: "Discuss real-world scenarios, performance considerations, or architectural patterns.",
             expectedConcepts: ["best-practices", "problem-solving"]
           }
         ],
         isFallback: true
    });
  }
};

export const getServiceStatus = async () => {
  const available = await isServiceAvailable();
  return {
    url: AI_SERVICE_URL,
    available,
    mode: available ? "ai" : "mock"
  };
};
