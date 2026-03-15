import { io, Socket } from "socket.io-client";

const WS_URL = import.meta.env.VITE_WS_URL ?? "http://localhost:8001";

let socket: Socket | null = null;

export function connectToSession(sessionId: string, token: string): Socket {
  if (socket?.connected) {
    socket.disconnect();
  }
  socket = io(WS_URL, {
    auth: { token },
    query: { session_id: sessionId },
    reconnection: true,
    reconnectionAttempts: 5,
    reconnectionDelay: 1000,
    transports: ["websocket"],
  });

  socket.on("connect", () =>
    console.log("Connected to session:", sessionId)
  );
  socket.on("disconnect", (reason) =>
    console.log("Disconnected:", reason)
  );
  socket.on("connect_error", (err) =>
    console.error("Socket error:", err)
  );

  return socket;
}

export function getSocket(): Socket | null {
  return socket;
}

export function disconnectSession(): void {
  if (socket) {
    socket.disconnect();
    socket = null;
  }
}
