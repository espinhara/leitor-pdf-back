const express = require('express');
const mongoose = require('mongoose');
const dotenv = require('dotenv');
const cors = require('cors');
const bodyParser = require('body-parser');

dotenv.config();

const app = express();
app.use(cors());
app.use(bodyParser.json());

mongoose.connect(process.env.MONGO_URI)
  .then(() => console.log('MongoDB conectado'))
  .catch(err => console.error('Erro Mongo:', err));

// Schema para contract_templates
const templateSchema = new mongoose.Schema({
  contract_id: { type: String, required: true },  // ID do contrato (ex: 'isla_2025')
  variable_name: { type: String, required: true },  // ex: 'buyer_name' (underline_case inglês)
  value: { type: String, required: true },  // Valor a substituir
});

const Template = mongoose.model('ContractTemplate', templateSchema);

// API: Listar todos por contract_id
app.get('/api/templates/:contract_id', async (req, res) => {
  try {
    const templates = await Template.find({ contract_id: req.params.contract_id });
    res.json(templates);
  } catch (err) {
    res.status(500).json({ error: 'Erro ao listar' });
  }
});

// API: Criar novo
app.post('/api/templates', async (req, res) => {
  try {
    const newTemplate = new Template(req.body);
    await newTemplate.save();
    res.json(newTemplate);
  } catch (err) {
    res.status(500).json({ error: 'Erro ao criar' });
  }
});

// API: Editar por ID
app.put('/api/templates/:id', async (req, res) => {
  try {
    const updated = await Template.findByIdAndUpdate(req.params.id, req.body, { new: true });
    res.json(updated);
  } catch (err) {
    res.status(500).json({ error: 'Erro ao editar' });
  }
});

// API: Deletar por ID
app.delete('/api/templates/:id', async (req, res) => {
  try {
    await Template.findByIdAndDelete(req.params.id);
    res.json({ message: 'Deletado' });
  } catch (err) {
    res.status(500).json({ error: 'Erro ao deletar' });
  }
});

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => console.log(`Server rodando na porta ${PORT}`));