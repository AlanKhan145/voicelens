export interface Session {
  id: string;
  name: string;
  createdAt: string;
  status: "recording" | "processing" | "completed";
}

export interface CreateSessionRequest {
  name: string;
}
