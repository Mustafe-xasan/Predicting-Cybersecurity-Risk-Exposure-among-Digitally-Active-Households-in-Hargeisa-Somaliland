import "dotenv/config";

const ML_SERVICE_URL = process.env.ML_SERVICE_URL || "http://localhost:8000";

export interface MLPredictionResponse {
  riskLevel: string;
  probabilities: {
    Low: number;
    Medium: number;
    High: number;
  };
  explanations?: Array<{feature: string, score: number}>;
}

export const predictRisk = async (householdData: any): Promise<MLPredictionResponse> => {
  try {
    const response = await fetch(`${ML_SERVICE_URL}/predict`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(householdData),
    });

    if (!response.ok) {
      throw new Error(`ML Service responded with status: ${response.status}`);
    }

    return (await response.json()) as MLPredictionResponse;
  } catch (error) {
    console.error("Error communicating with ML Service:", error);
    throw new Error("Failed to get prediction from ML Service.");
  }
};

export const getMLMetrics = async () => {
  try {
    const response = await fetch(`${ML_SERVICE_URL}/metrics`);
    if (!response.ok) {
      throw new Error(`ML Service responded with status: ${response.status}`);
    }
    return await response.json();
  } catch (error) {
    console.error("Error fetching metrics from ML Service:", error);
    throw new Error("Failed to get metrics from ML Service.");
  }
};
