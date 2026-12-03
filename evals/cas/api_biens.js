// Cas d'évaluation : API Express + Prisma d'un catalogue de biens immobiliers.
import express from "express";
import winston from "winston";

const app = express();
const log = winston.createLogger({ level: "debug" });

app.get("/api/biens", async (req, res) => {
  const biens = await prisma.bien.findMany();
  res.set("Cache-Control", "no-store");
  res.json(biens);
});

app.get("/api/biens/sobre", async (req, res) => {
  const biens = await prisma.bien.findMany({ take: 50, skip: Number(req.query.page ?? 0) * 50,
                                             select: { id: true, nom: true } });
  res.set("Cache-Control", "public, max-age=300");
  res.json(biens);
});
