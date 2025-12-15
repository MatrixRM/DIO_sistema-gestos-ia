# 🎨 Sistema de Interpretação de Gestos com IA

> **Desafio DIO**: Construindo um Sistema de Interpretação de Gestos com Python e Machine Learning

Sistema inteligente de desenho por gestos usando visão computacional (MediaPipe) e Inteligência Artificial generativa (OpenAI DALL-E 3 e GPT-4 Vision) para transformar desenhos manuais em arte profissional.

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green.svg)](https://opencv.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-Hands-orange.svg)](https://mediapipe.dev/)
[![OpenAI](https://img.shields.io/badge/OpenAI-DALL--E%203-purple.svg)](https://openai.com/)

---

## 📋 Índice

- [Sobre](#-sobre)
- [Funcionalidades](#-funcionalidades)
- [Demonstração](#-demonstração)
- [Tecnologias](#-tecnologias)
- [Pré-requisitos](#-pré-requisitos)
- [Instalação](#-instalação)
- [Configuração](#-configuração)
- [Como Usar](#-como-usar)
- [Controles](#-controles)
- [Estrutura do Projeto](#-estrutura-do-projeto)
- [Contribuindo](#-contribuindo)
- [Licença](#-licença)

---

## 🎯 Sobre

Este projeto combina **visão computacional** e **IA generativa** para criar uma experiência única de desenho interativo:

1. **Desenhe no ar** usando apenas gestos das mãos (sem mouse ou caneta)
2. **Detecção em tempo real** de gestos com MediaPipe Hands
3. **Transformação por IA** - DALL-E 3 recria seu desenho em arte profissional
4. **Análise inteligente** com GPT-4 Vision para entender o que foi desenhado

Desenvolvido como parte do desafio da **Digital Innovation One (DIO)** sobre Machine Learning e Python.

---

## ✨ Funcionalidades

### 🖐️ Detecção de Gestos
- **1 dedo levantado** (indicador): Modo desenho
- **2 dedos levantados** (indicador + médio): Modo navegação (não desenha)
- Suavização de movimento para linhas mais naturais
- Detecção precisa com MediaPipe Hands

### 🎨 Ferramentas de Desenho
- **6 cores** disponíveis (Azul, Verde, Vermelho, Amarelo, Branco, Rosa)
- **Espessura ajustável** do pincel (2-30px)
- Canvas em tempo real com visualização lado a lado
- Salvar desenhos em alta qualidade

### 🤖 Inteligência Artificial
- **DALL-E 3**: Gera versões profissionais do seu desenho
- **GPT-4 Vision**: Analisa e identifica o que foi desenhado
- **Comparação automática**: Visualize seu desenho vs. versão IA
- Exporta prompts reutilizáveis para outras ferramentas

---

## 🎬 Demonstração

### Interface do Sistema
```
┌─────────────────────────────────────────────────────────┐
│  🎥 Webcam + Detecção de Mãos                           │
│  Status: DESENHANDO / NAVEGAÇÃO / ESPERANDO GESTO      │
│                                                         │
│  [Visualização em tempo real do desenho]               │
│                                                         │
│  Verde | 8px | IA:ON                                   │
│  C=Limpar | S=Salvar | R=Gerar IA | 1-6=Cores         │
└─────────────────────────────────────────────────────────┘
```

### Fluxo de Trabalho

```mermaid
graph LR
A[Desenho Manual] --> B[MediaPipe]
B --> C[Canvas Digital]
C --> D[GPT-4 Vision]
D --> E[DALL-E 3]
E --> F[Arte Profissional]
```

---

## 🛠️ Tecnologias

| Tecnologia | Descrição | Versão |
|------------|-----------|--------|
| **Python** | Linguagem principal | 3.10+ |
| **OpenCV** | Processamento de vídeo e imagens | 4.x |
| **MediaPipe** | Detecção de mãos em tempo real | Latest |
| **NumPy** | Computação numérica | Latest |
| **OpenAI API** | DALL-E 3 + GPT-4 Vision | Latest |
| **Pillow** | Manipulação de imagens | Latest |
| **python-dotenv** | Gerenciamento de variáveis de ambiente | Latest |

---

## 📦 Pré-requisitos

- **Python 3.10** ou superior
- **Webcam** funcional
- **Conta OpenAI** com créditos (para recursos de IA)
- **Sistema Operacional**: Windows 10/11, Linux, macOS

---

## 🚀 Instalação

### 1. Clone o repositório
```bash
git clone https://github.com/seu-usuario/sistema-gestos-ia.git
cd sistema-gestos-ia
```

### 2. Crie um ambiente virtual
```bash
# Windows
python -m venv env310
.\env310\Scripts\activate

# Linux/macOS
python3 -m venv env310
source env310/bin/activate
```

### 3. Instale as dependências
```bash
pip install -r requirements.txt
```

**Ou instale manualmente:**
```bash
pip install opencv-python mediapipe numpy pillow requests python-dotenv openai
```

---

## ⚙️ Configuração

### 1. Obtenha sua API Key da OpenAI

1. Acesse [OpenAI Platform](https://platform.openai.com/api-keys)
2. Crie uma nova API Key
3. **Adicione créditos** na sua conta (necessário para DALL-E 3)

### 2. Configure o arquivo `.env`

Crie um arquivo `.env` na raiz do projeto:

```env
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

⚠️ **Importante**: 
- Nunca compartilhe sua API Key
- Adicione `.env` ao `.gitignore`
- Custos: ~$0.04 por imagem gerada com DALL-E 3

---

## 🎮 Como Usar

### Iniciar o Sistema

```bash
python main.py
```

### Fluxo Básico

1. **Posicione-se** na frente da webcam
2. **Desenhe** levantando apenas o dedo indicador
3. **Navegue** levantando indicador + médio (sem desenhar)
4. **Pressione R** para gerar versão IA do seu desenho
5. **Aguarde 10-30s** para geração da imagem

---

## ⌨️ Controles

### Gestos das Mãos
| Gesto | Ação |
|-------|------|
| 👆 **1 dedo** (indicador) | Desenha no canvas |
| ✌️ **2 dedos** (indicador + médio) | Navega sem desenhar |

### Teclas do Teclado
| Tecla | Função |
|-------|--------|
| `C` | Limpar canvas |
| `S` | Salvar desenho atual |
| `R` | 🤖 **Gerar imagem com IA** |
| `1-6` | Trocar cor do pincel |
| `+` / `=` | Aumentar espessura |
| `-` | Diminuir espessura |
| `ESC` | Sair do programa |

### Cores Disponíveis
1. 🔵 Azul
2. 🟢 Verde (padrão)
3. 🔴 Vermelho
4. 🟡 Amarelo
5. ⚪ Branco
6. 🟣 Rosa

---

## 📁 Estrutura do Projeto

```
sistema-gestos-ia/
│
├── main.py                 # Arquivo principal do sistema
├── cleanup.py              # Script de limpeza de arquivos temporários
├── README.md               # Documentação
├── .env                    # Variáveis de ambiente (não versionado)
├── .gitignore              # Arquivos ignorados pelo Git
│
├── env310/                 # Ambiente virtual Python
│   ├── Scripts/            # Executáveis (Windows)
│   ├── Lib/                # Bibliotecas instaladas
│   └── ...
│
└── output/                 # Arquivos gerados (criado automaticamente)
    ├── desenho_*.png       # Desenhos salvos
    ├── ia_gerada_*.png     # Imagens geradas pela IA
    ├── comparacao_*.png    # Comparações lado a lado
    └── prompt_ia_*.txt     # Prompts exportados
```

---

## 🎨 Exemplos de Saída

Quando você pressiona `R`, o sistema gera três arquivos:

1. **`ia_gerada_TIMESTAMP.png`** - Versão profissional do seu desenho
2. **`comparacao_TIMESTAMP.png`** - Comparação lado a lado
3. **`prompt_ia_TIMESTAMP.txt`** - Prompt usado (reutilizável)

---

## 🧹 Limpeza de Arquivos

Para limpar arquivos temporários e outputs:

```bash
python cleanup.py
```

Isso removerá:
- Arquivos `temp_*.png`
- Todos os `.png` gerados
- Arquivos `.txt` de prompts
- Cache do Python (`__pycache__`)

---

## 🐛 Solução de Problemas

### Erro: "Canvas vazio"
- Certifique-se de desenhar algo antes de pressionar `R`

### Erro: "API Key inválida"
- Verifique se a chave no `.env` está correta
- Confira se não há espaços extras na chave

### Erro: "Sem créditos OpenAI"
- Adicione créditos em [OpenAI Billing](https://platform.openai.com/account/billing)

### Webcam não detectada
- Verifique se a webcam está conectada e habilitada
- Teste com outro aplicativo (Câmera do Windows)

### Mãos não detectadas
- Melhore a iluminação do ambiente
- Posicione a mão a ~50cm da câmera
- Evite fundos muito complexos

---

## 🤝 Contribuindo

Contribuições são bem-vindas! Siga estes passos:

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/MinhaFeature`)
3. Commit suas mudanças (`git commit -m 'Adiciona MinhaFeature'`)
4. Push para a branch (`git push origin feature/MinhaFeature`)
5. Abra um Pull Request

---

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 👨‍💻 Autor

Desenvolvido por **Roberto Mânica** como parte do desafio da **Digital Innovation One (DIO)**

- 🌐 **DIO**: [robertomanica](https://web.dio.me/users/robertomanica/?tab=achievements)
- 💼 **LinkedIn**: [Roberto Mânica](https://www.linkedin.com/in/roberto-m%C3%A2nica-0876a21b7/)
- 🐱 **GitHub**: [@MatrixRM](https://github.com/MatrixRM)

---

## 🙏 Agradecimentos

- **Digital Innovation One (DIO)** pelo desafio e aprendizado
- **Google MediaPipe** pela tecnologia de detecção de mãos
- **OpenAI** pelas APIs de IA generativa
- Comunidade open-source de Python e ML

---

## 📚 Recursos Adicionais

- [Documentação MediaPipe Hands](https://google.github.io/mediapipe/solutions/hands.html)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)
- [OpenCV Python Tutorials](https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html)

---

<div align="center">

**⭐ Se este projeto te ajudou, considere dar uma estrela!**

![Made with Python](https://img.shields.io/badge/Made%20with-Python-1f425f.svg)
![Made with Love](https://img.shields.io/badge/Made%20with-❤-red.svg)

</div>
