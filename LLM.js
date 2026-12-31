
import { GoogleGenAI } from "@google/genai";
import { createServer } from "node:http";

const ai = new GoogleGenAI({
    apiKey: process.env.GEMINI_API_KEY
});

const History = [];

async function Chatting(userProblem) {

    History.push({
        type: "user_input",
        content: [{ type: "text", text: userProblem }]
    });

    const interaction = await ai.interactions.create({
        model: "gemini-3.5-flash-lite",
        input: History,
        store: false
    });

    if (interaction.steps) {
        History.push(...interaction.steps);
    }

    return interaction.output_text;
}

const server = createServer(async (req, res) => {

    res.setHeader("Content-Type", "application/json");

    if (req.method === "POST" && req.url === "/chat") {

        let body = "";

        req.on("data", chunk => {
            body += chunk;
        });

        req.on("end", async () => {
            try {
                const { message } = JSON.parse(body);

                if (!message || !message.trim()) {
                    res.writeHead(400);
                    return res.end(JSON.stringify({
                        error: "Message cannot be empty"
                    }));
                }

                const reply = await Chatting(message);

                res.writeHead(200);
                res.end(JSON.stringify({ reply }));

            } catch (error) {
                console.error(error);
                res.writeHead(500);
                res.end(JSON.stringify({
                    error: "Something went wrong"
                }));
            }
        });

    } else if (req.method === "POST" && req.url === "/reset") {

        History.length = 0;

        res.writeHead(200);
        res.end(JSON.stringify({ message: "Chat history cleared" }));

    } else {
        res.writeHead(404);
        res.end(JSON.stringify({ error: "Route not found" }));
    }
});


const PORT = process.env.PORT || 3000;

server.listen(PORT, "0.0.0.0", () => {
    console.log(`Lucy backend running on port ${PORT}`);
});
