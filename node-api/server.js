const express = require('express');
const { Pool } = require('pg');

const app = express();
const PORT = 3000;

// Host "postgres" = nombre del servicio en docker-compose (no localhost)
const pool = new Pool({
  host: process.env.POSTGRES_HOST || 'postgres',
  port: 5432,
  user: process.env.POSTGRES_USER,
  password: process.env.POSTGRES_PASSWORD,
  database: process.env.POSTGRES_DB,
});

app.get('/api/info', (req, res) => {
  res.json({
    proyecto: 'Taller Docker - Univalle Tulua',
    integrantes: ['Velandia', 'Alejo', 'Castro'],
    servicio: 'node-api',
    hora: new Date().toISOString(),
  });
});

app.get('/api/db', async (req, res) => {
  try {
    const r = await pool.query('SELECT NOW() AS ahora, current_database() AS base');
    res.json({ conexion: 'ok', ...r.rows[0] });
  } catch (e) {
    res.status(500).json({ conexion: 'error', detalle: e.message });
  }
});

app.listen(PORT, () => console.log(`API escuchando en puerto ${PORT}`));
