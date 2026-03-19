import express from "express";
import { execSync } from "child_process";
import mysql from "mysql";
import crypto from "crypto";
import fs from "fs";

const app = express();
app.use(express.json());

// 1. SQL Injection
app.get("/user", (req, res) => {
  const db = mysql.createConnection({ host: "localhost", user: "root", password: "password123", database: "app" });
  const query = "SELECT * FROM users WHERE id = '" + req.query.id + "'";
  db.query(query, (err, results) => {
    res.json(results);
  });
});

// 2. OS Command Injection
app.get("/ping", (req, res) => {
  const host = req.query.host as string;
  const result = execSync("ping -c 1 " + host);
  res.send(result.toString());
});

// 3. Path Traversal
app.get("/file", (req, res) => {
  const filename = req.query.name as string;
  const content = fs.readFileSync("/var/data/" + filename, "utf-8");
  res.send(content);
});

// 4. Hardcoded Secret
const AWS_SECRET_KEY = "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY";
const API_TOKEN = "ghp_abc123def456ghi789jkl012mno345pqr678";

// 5. Weak Cryptography
function hashPassword(password: string): string {
  return crypto.createHash("md5").update(password).digest("hex");
}

// 6. Cross-Site Scripting (XSS)
app.get("/search", (req, res) => {
  const q = req.query.q;
  res.send("<h1>Results for: " + q + "</h1>");
});

// 7. Insecure Deserialization
app.post("/data", (req, res) => {
  const obj = eval("(" + req.body.payload + ")");
  res.json(obj);
});

// 8. Insecure HTTP (no TLS)
app.listen(3000, () => {
  console.log("Server running on http://0.0.0.0:3000");
});
