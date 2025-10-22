const express = require('express');
const { spawn } = require('child_process');
const path = require('path');

const app = express();
const PORT = 3000;

app.use(express.json());

// Endpoint para analizar el CSV con Python
app.get('/analizar-cotizacion', (req, res) => {
  const csvPath = path.join(__dirname, 'cotizacion.csv');
  
  // Spawn del proceso Python
  const pythonProcess = spawn('python', ['analizar_cotizacion.py', csvPath]);
  
  let dataString = '';
  let errorString = '';
  
  // Capturar la salida estándar
  pythonProcess.stdout.on('data', (data) => {
    dataString += data.toString();
  });
  
  // Capturar errores
  pythonProcess.stderr.on('data', (data) => {
    errorString += data.toString();
  });
  
  // Cuando el proceso termina
  pythonProcess.on('close', (code) => {
    if (code !== 0) {
      console.error('Error en Python:', errorString);
      return res.status(500).json({ 
        error: 'Error al procesar el CSV',
        details: errorString 
      });
    }
    
    try {
      const resultado = JSON.parse(dataString);
      res.json(resultado);
    } catch (error) {
      res.status(500).json({ 
        error: 'Error al parsear respuesta de Python',
        details: error.message 
      });
    }
  });
});

// Endpoint adicional para análisis específico
app.post('/analizar-accion', (req, res) => {
  const { nombre } = req.body;
  const csvPath = path.join(__dirname, 'cotizacion.csv');
  
  const pythonProcess = spawn('python', ['analizar_cotizacion.py', csvPath, nombre]);
  
  let dataString = '';
  let errorString = '';
  
  pythonProcess.stdout.on('data', (data) => {
    dataString += data.toString();
  });
  
  pythonProcess.stderr.on('data', (data) => {
    errorString += data.toString();
  });
  
  pythonProcess.on('close', (code) => {
    if (code !== 0) {
      return res.status(500).json({ 
        error: 'Error al procesar el CSV',
        details: errorString 
      });
    }
    
    try {
      const resultado = JSON.parse(dataString);
      res.json(resultado);
    } catch (error) {
      res.status(500).json({ 
        error: 'Error al parsear respuesta',
        details: error.message 
      });
    }
  });
});

app.listen(PORT, () => {
  console.log(`Servidor ejecutándose en http://localhost:${PORT}`);
  console.log(`Endpoints disponibles:`);
  console.log(`  GET  /analizar-cotizacion - Análisis completo del CSV`);
  console.log(`  POST /analizar-accion - Análisis de acción específica (enviar {nombre: "BBVA"})`);
});