const express = require('express');
const cors = require('cors');
const { google } = require('googleapis');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 5000;

app.use(cors());
app.use(express.json());

const auth = new google.auth.GoogleAuth({
  credentials: {
    type: process.env.GOOGLE_TYPE,
    project_id: process.env.GOOGLE_PROJECT_ID,
    private_key: process.env.GOOGLE_PRIVATE_KEY.replace(/\n/g, "\n"),
    client_email: process.env.GOOGLE_CLIENT_EMAIL,
  },
  scopes: ["https://www.googleapis.com/auth/spreadsheets"],
});

const sheets = google.sheets({ version: "v4", auth });
const SPREADSHEET_ID = process.env.SPREADSHEET_ID;

app.post("/api/registrations", async (req, res) => {
  const { name, email, interest, message } = req.body;

  if (!name || !email)
    return res.status(400).json({ error: "Name and email are required" });

  try {
    await sheets.spreadsheets.values.append({
      spreadsheetId: SPREADSHEET_ID,
      range: "Sheet1!A:E",
      valueInputOption: "RAW",
      requestBody: {
        values: [[new Date().toISOString(), name, email, interest || "General", message || ""]],
      },
    });

    res.status(201).json({ success: true });
  } catch (err) {
    console.error("Error writing to Google Sheet:", err);
    res.status(500).json({ error: "Failed to save to Google Sheet" });
  }
});

app.listen(PORT, () => {
  console.log();
});
