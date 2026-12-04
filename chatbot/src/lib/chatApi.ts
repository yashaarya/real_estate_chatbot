import { RealEstateData } from "@/data/realEstateData";

export interface ChatHistoryMessage {
  text: string;
  isUser: boolean;
}

interface ChatRequest {
  message: string;
  dataset: RealEstateData[];
  history: ChatHistoryMessage[];
}

interface ChatResponse {
  reply: string;
}

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL?.replace(/\/+$/, "") ?? "";

export async function sendChatMessage(
  request: ChatRequest,
): Promise<ChatResponse> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/api/chat/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    });
  } catch {
    throw new Error("Could not connect to the Django API. Check that the backend is running.");
  }

  let body: unknown;
  try {
    body = await response.json();
  } catch {
    throw new Error("The Django API returned an invalid response.");
  }

  if (!response.ok) {
    const error =
      typeof body === "object" &&
      body !== null &&
      "error" in body &&
      typeof body.error === "string"
        ? body.error
        : "The AI service could not complete the request.";
    throw new Error(error);
  }

  if (
    typeof body !== "object" ||
    body === null ||
    !("reply" in body) ||
    typeof body.reply !== "string" ||
    !body.reply.trim()
  ) {
    throw new Error("The Django API returned an empty chat response.");
  }

  return { reply: body.reply };
}
