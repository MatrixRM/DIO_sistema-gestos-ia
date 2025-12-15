import cv2
import numpy as np
import mediapipe as mp
from collections import deque
from datetime import datetime
import os
from dotenv import load_dotenv
import requests
import io
from PIL import Image

# Carregar variáveis do arquivo .env
load_dotenv()

# Configurar OpenAI API (DALL-E 3 + GPT-4 Vision)
# Obtenha sua chave em: https://platform.openai.com/api-keys
# Configure no arquivo .env: OPENAI_API_KEY=sua_chave
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
ai_available = bool(OPENAI_API_KEY and OPENAI_API_KEY != "sua_chave_aqui")
image_gen_available = ai_available

if ai_available:
    print("✓ OpenAI configurada! DALL-E 3 + GPT-4 Vision disponíveis")
else:
    print("⚠ OpenAI não configurada. Funcionalidades de IA desabilitadas.")
    print("  Configure OPENAI_API_KEY no .env para habilitar")

# Inicializar MediaPipe Hands com configurações otimizadas
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.8,  # Aumentado para maior precisão
    min_tracking_confidence=0.8,   # Aumentado para rastreamento mais suave
    model_complexity=1              # Modelo mais preciso
)

# Inicializar webcam
cap = cv2.VideoCapture(0)
cap.set(3, 1280)  # Largura
cap.set(4, 720)   # Altura

# Canvas para desenho
canvas = None
prev_x, prev_y = None, None
drawing_active = False

# Suavização de movimento (filtro de média móvel)
position_buffer = deque(maxlen=5)  # Buffer para suavizar posição

# Configurações de cor
colors = {
    '1': (255, 0, 0),      # Azul
    '2': (0, 255, 0),      # Verde
    '3': (0, 0, 255),      # Vermelho
    '4': (0, 255, 255),    # Amarelo
    '5': (255, 255, 255),  # Branco
    '6': (255, 0, 255),    # Rosa
}
current_color = colors['2']
color_name = "Verde"
brush_thickness = 8

# Estado do LLM
llm_processing = False

print("=" * 80)
print("SISTEMA DE DESENHO INTELIGENTE COM IA (MediaPipe + OpenAI)")
print("=" * 80)
print("Controles de Desenho:")
print("  - Apenas INDICADOR levantado: DESENHA")
print("  - Indicador + Médio levantados: MOVE sem desenhar")
print("")
print("Teclas:")
print("  C: Limpar canvas")
print("  S: Salvar desenho")
print("  R: GERAR IMAGEM COM IA - DALL-E 3 recria seu desenho!")
print("  1-6: Trocar cor (Azul, Verde, Vermelho, Amarelo, Branco, Rosa)")
print("  +/-: Ajustar espessura")
print("  ESC: Sair")
print("=" * 80)
if image_gen_available:
    print("✅ Geração de imagens ATIVA (OpenAI DALL-E 3)")
else:
    print("⚠ Geração de imagens DESABILITADA - Configure OPENAI_API_KEY no .env")
print("=" * 80)

# Funções auxiliares para IA
def save_canvas(canvas, filename="drawing.png"):
    """Salva o canvas atual"""
    cv2.imwrite(filename, canvas)
    print(f"✓ Desenho salvo: {filename}")
    return filename

def interpret_drawing(canvas):
    """Interpreta o desenho usando GPT-4 Vision"""
    if not ai_available:
        print("⚠ OpenAI não disponível. Configure OPENAI_API_KEY no arquivo .env")
        return None
    
    temp_file = None
    try:
        print("\n🤖 Analisando desenho com IA...")
        
        # Verificar se há conteúdo no canvas
        if np.sum(canvas) == 0:
            print("⚠ Canvas vazio! Desenhe algo primeiro.")
            return None
        
        # Criar nome único para arquivo temporário
        import time
        temp_file = f"temp_drawing_{int(time.time())}.png"
        cv2.imwrite(temp_file, canvas)
        
        # Pequeno delay para garantir que o arquivo foi escrito
        time.sleep(0.1)
        
        # Carregar e enviar imagem
        from PIL import Image
        img = Image.open(temp_file)
        
        # Prompt para interpretação
        prompt = """Analise este desenho feito à mão e em português:
1. Identifique o que foi desenhado
2. Descreva os elementos principais
3. Avalie a qualidade (formas, proporções)
4. Sugira melhorias específicas
5. Dê uma nota de 0-10

Seja detalhado e construtivo."""
        
        print("⚠ Função interpret_drawing desabilitada (Gemini removido)")
        print("💡 Use a tecla [R] para gerar imagens com DALL-E 3")
        
        # Fechar a imagem antes de deletar
        img.close()
        
        # Limpar arquivo temporário com retry
        time.sleep(0.2)
        try:
            if os.path.exists(temp_file):
                os.remove(temp_file)
        except:
            pass  # Ignorar se não conseguir deletar
        
        return None
        
    except Exception as e:
        print(f"❌ Erro ao interpretar: {e}")
        print("💡 Dica: Verifique se sua chave API está correta no arquivo .env")
        
        # Tentar limpar arquivo temporário
        try:
            if temp_file and os.path.exists(temp_file):
                import time
                time.sleep(0.2)
                os.remove(temp_file)
        except:
            pass
        
        return None

def improve_drawing(canvas):
    """Sugere melhorias e gera versão aprimorada"""
    if not ai_available:
        print("⚠ OpenAI não disponível. Configure OPENAI_API_KEY no arquivo .env")
        return None
    
    temp_file = None
    try:
        print("\n🎨 Gerando sugestões de melhoria...")
        
        # Verificar se há conteúdo no canvas
        if np.sum(canvas) == 0:
            print("⚠ Canvas vazio! Desenhe algo primeiro.")
            return None
        
        # Criar nome único para arquivo temporário
        import time
        temp_file = f"temp_improve_{int(time.time())}.png"
        cv2.imwrite(temp_file, canvas)
        
        # Pequeno delay para garantir que o arquivo foi escrito
        time.sleep(0.1)
        
        # Carregar e enviar imagem
        from PIL import Image
        img = Image.open(temp_file)
        
        # Prompt para melhoria
        prompt = """Analise este desenho e forneça em português:

1. O que precisa ser melhorado (proporções, simetria, detalhes)
2. Técnicas de desenho recomendadas
3. Passos específicos para refazer melhor
4. Dicas de anatomia ou perspectiva (se aplicável)
5. Referências que podem ajudar

Seja específico e didático."""
        
        print("⚠ Função improve_drawing desabilitada (Gemini removido)")
        print("💡 Use a tecla [R] para gerar imagens com DALL-E 3")
        
        # Fechar a imagem antes de deletar
        img.close()
        
        # Limpar arquivo temporário com retry
        time.sleep(0.2)
        try:
            if os.path.exists(temp_file):
                os.remove(temp_file)
        except:
            pass  # Ignorar se não conseguir deletar
        
        return None
        
    except Exception as e:
        print(f"❌ Erro ao gerar melhorias: {e}")
        print("💡 Dica: Verifique se sua chave API está correta no arquivo .env")
        
        # Tentar limpar arquivo temporário
        try:
            if temp_file and os.path.exists(temp_file):
                import time
                time.sleep(0.2)
                os.remove(temp_file)
        except:
            pass
        
        return None

def recreate_drawing(canvas):
    """Usa IA para gerar um prompt de imagem profissional baseado no desenho"""
    if not ai_available:
        print("⚠ OpenAI não disponível. Configure OPENAI_API_KEY no arquivo .env")
        return None
    
    temp_file = None
    try:
        print("\n🎨 Gerando prompt de IA para recrear desenho...")
        
        # Verificar se há conteúdo no canvas
        if np.sum(canvas) == 0:
            print("⚠ Canvas vazio! Desenhe algo primeiro.")
            return None
        
        # Criar nome único para arquivo temporário
        import time
        temp_file = f"temp_recreate_{int(time.time())}.png"
        cv2.imwrite(temp_file, canvas)
        time.sleep(0.1)
        
        # Carregar e enviar imagem
        from PIL import Image
        img = Image.open(temp_file)
        
        # Prompt para criar descrição DETALHADA para geração de imagens
        prompt = """Analise este desenho feito à mão e crie um PROMPT DETALHADO em inglês para gerar uma imagem realista/artística deste desenho em ferramentas como DALL-E, Midjourney ou Stable Diffusion.

O prompt deve incluir:
1. Objeto/cena principal com detalhes específicos
2. Estilo artístico (realistic photo, oil painting, digital art, 3D render, etc)
3. Iluminação e atmosfera
4. Texturas e materiais
5. Cores e paleta
6. Qualidade (professional, high quality, 4K, detailed, etc)
7. Perspectiva e composição

Formato: Crie um prompt único e completo, otimizado para geração de imagens.
Exemplo: "A majestic red dragon with golden scales, realistic 3D render, dramatic lighting, volumetric fog, cinematic composition, highly detailed textures, fantasy art style, 4K, professional quality"

Responda APENAS com o prompt em inglês, sem explicações adicionais."""
        
        print("   1/2 - 🤖 GPT-4 Vision analisando seu desenho...")
        
        # Converter imagem para base64 para enviar ao GPT-4 Vision
        import base64
        
        # Reabrir imagem para análise
        with open(temp_file, "rb") as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        try:
            from openai import OpenAI
        except ImportError:
            import subprocess
            print("      Instalando openai...")
            subprocess.check_call([
                r'.\env310\Scripts\pip.exe', 'install', 'openai'
            ])
            from openai import OpenAI
        
        # Conectar ao OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        
        # Usar GPT-4 Vision para analisar o desenho
        vision_prompt = """Analise este desenho feito à mão e descreva EXATAMENTE o que vê em detalhes:
1. Qual objeto ou forma foi desenhado? (seja MUITO específico)
2. Quantas formas/elementos existem?
3. Que cores foram usadas?
4. É um objeto simples ou uma cena complexa?
5. Parece ser: objeto 3D, pessoa, animal, paisagem, símbolo?

Responda em formato direto: "É um [objeto] [cor] com [características]"
Seja preciso e conciso."""

        try:
            print("      Enviando desenho para análise...")
            response = client.chat.completions.create(
                model="gpt-4o",  # ou gpt-4-turbo se tiver acesso
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": vision_prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{image_data}",
                                    "detail": "low"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=300
            )
            
            # Obter descrição do GPT-4 Vision
            description = response.choices[0].message.content.strip()
            print(f"      ✓ GPT-4 Vision: {description[:80]}...")
            
            # Criar prompt para DALL-E 3 baseado na análise
            ai_prompt = (
                f"Create a professional, clean illustration based on this child's drawing: {description}. "
                f"Transform the simple sketch into a polished artwork while preserving the original charm and essence. "
                f"Use natural textures, soft lighting, and refined details. "
                f"The style should be warm and heartfelt, combining professional illustration techniques with the innocent creativity of the original drawing. "
                f"Maintain the core shapes and composition but elevate the execution with smooth lines, balanced colors, and subtle depth. "
                f"Art style: modern digital illustration with natural media textures."
            )
            
            ai_prompt_pt = f"Ilustração profissional baseada no desenho: {description}"
            
        except Exception as vision_err:
            print(f"      ⚠ Erro no GPT-4 Vision: {vision_err}")
            print("      Usando análise automática como fallback...")
            
            # Fallback: análise simples por cores
            if len(canvas.shape) == 3:
                mask = np.any(canvas > 30, axis=2)
                colored_pixels = canvas[mask]
                
                if len(colored_pixels) > 0:
                    avg_color = colored_pixels.mean(axis=0)
                    b, g, r = avg_color
                    
                    if g > r and g > b:
                        color_desc = "green"
                    elif r > g and r > b:
                        color_desc = "red"
                    elif b > r and b > g:
                        color_desc = "blue"
                    else:
                        color_desc = "colorful"
                    
                    ai_prompt = (
                        f"Create a professional, clean illustration based on this child's drawing: a {color_desc} sketch. "
                        f"Transform the simple sketch into a polished artwork while preserving the original charm and essence. "
                        f"Use natural textures, soft lighting, and refined details. Modern digital illustration with natural media textures."
                    )
                else:
                    ai_prompt = "Create a professional, clean illustration based on a child's sketch. Transform it into polished artwork with natural textures, soft lighting. Modern digital illustration style."
            else:
                ai_prompt = "Create a professional, clean illustration from a hand-drawn sketch. Polished artwork with natural textures and soft lighting. Modern digital illustration style."
            
            ai_prompt_pt = "Ilustração profissional baseada em desenho infantil"
        
        print(f"   ✓ Prompt criado para DALL-E 3!")
        
        print("\n   2/2 - 🎨 Gerando imagem com IA...")
        
        # Gerar imagem se API estiver configurada
        generated_image = None
        if image_gen_available:
            try:
                print("      Instalando biblioteca openai se necessário...")
                try:
                    from openai import OpenAI
                except ImportError:
                    import subprocess
                    print("      Instalando openai...")
                    subprocess.check_call([
                        r'.\env310\Scripts\pip.exe', 'install', 'openai'
                    ])
                    from openai import OpenAI
                
                print("      Conectando ao OpenAI (DALL-E 3)...")
                client = OpenAI(api_key=OPENAI_API_KEY)
                
                print("      Gerando imagem com DALL-E 3 (aguarde 10-30s)...")
                print(f"      Prompt: {ai_prompt[:80]}...")
                
                # Gerar imagem com DALL-E 3
                response = client.images.generate(
                    model="dall-e-3",
                    prompt=ai_prompt,
                    size="1024x1024",
                    quality="standard",
                    n=1
                )
                
                image_url = response.data[0].url
                print(f"      ✓ Imagem gerada! Baixando...")
                
                # Baixar imagem
                img_response = requests.get(image_url, timeout=30)
                if img_response.status_code == 200:
                    # Salvar imagem gerada
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    output_file = f"ia_gerada_{timestamp}.png"
                    
                    generated_image = Image.open(io.BytesIO(img_response.content))
                    generated_image.save(output_file)
                    
                    # Converter para OpenCV
                    img_array = np.array(generated_image)
                    img_cv = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                    
                    # Redimensionar para o tamanho do canvas
                    h, w = canvas.shape[:2]
                    img_cv_resized = cv2.resize(img_cv, (w, h))
                    
                    print(f"      ✓ Imagem gerada com sucesso!")
                    
                    # Criar comparação lado a lado
                    comparison = np.zeros((h, w * 2, 3), dtype=np.uint8)
                    comparison[:, :w] = canvas if len(canvas.shape) == 3 else cv2.cvtColor(canvas, cv2.COLOR_GRAY2BGR)
                    comparison[:, w:] = img_cv_resized
                    
                    # Adicionar labels
                    cv2.putText(comparison, 'SEU DESENHO', (20, 40), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
                    cv2.putText(comparison, 'IA RECRIADA', (w + 20, 40), 
                               cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
                    
                    # Salvar comparação em arquivo
                    comparison_file = f"comparacao_{timestamp}.png"
                    cv2.imwrite(comparison_file, comparison)
                    print(f"      ✓ Comparação salva: {comparison_file}")
                    
                else:
                    print(f"      ❌ Erro ao baixar imagem")
                    generated_image = None
                    
            except Exception as e:
                print(f"      ❌ Erro ao gerar imagem: {e}")
                print(f"      💡 Tipo de erro: {type(e).__name__}")
                
                error_msg = str(e).lower()
                if 'unauthorized' in error_msg or '401' in error_msg or 'invalid' in error_msg:
                    print("      💡 API Key inválida! Verifique OPENAI_API_KEY no .env")
                    print("      🔗 Obtenha sua chave em: https://platform.openai.com/api-keys")
                elif 'quota' in error_msg or 'billing' in error_msg:
                    print("      💡 Sem créditos na conta OpenAI")
                    print("      💳 Adicione créditos em: https://platform.openai.com/account/billing")
                elif 'timeout' in error_msg:
                    print("      💡 Timeout - Tente novamente")
                
                generated_image = None
        else:
            print("      ⚠ OPENAI_API_KEY não configurada!")
            print("      Configure no arquivo .env para gerar imagens automaticamente")
            print("      🔗 Obtenha chave em: https://platform.openai.com/api-keys")
        
        # Salvar prompt em arquivo
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        prompt_file = f"prompt_ia_{timestamp}.txt"
        
        with open(prompt_file, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("PROMPT PARA GERAÇÃO DE IMAGEM COM IA\n")
            f.write("=" * 80 + "\n\n")
            f.write("-" * 80 + "\n")
            f.write("PROMPT EM INGLÊS (use em DALL-E, Midjourney, Stable Diffusion):\n")
            f.write("-" * 80 + "\n")
            f.write(ai_prompt + "\n\n")
            f.write("-" * 80 + "\n")
            f.write("PROMPT EM PORTUGUÊS:\n")
            f.write("-" * 80 + "\n")
            f.write(ai_prompt_pt + "\n\n")
            if generated_image:
                f.write("-" * 80 + "\n")
                f.write(f"IMAGEM GERADA: ia_gerada_{timestamp}.png\n")
                f.write("-" * 80 + "\n\n")
        
        print("\n" + "="*80)
        print("✨ IMAGEM GERADA COM IA!")
        print("="*80)
        print("\n📝 PROMPT USADO:")
        print("-" * 80)
        print(ai_prompt)
        print("-" * 80)
        if generated_image:
            print(f"\n💾 Imagem IA: ia_gerada_{timestamp}.png")
            print(f"📊 Comparação: comparacao_{timestamp}.png")
            print(f"📝 Prompt: {prompt_file}")
        else:
            if not image_gen_available:
                print("\n⚠ API Hugging Face não configurada!")
                print("📝 Configure HUGGINGFACE_API_KEY no arquivo .env")
                print("🔗 Obtenha grátis em: https://huggingface.co/settings/tokens")
            print(f"\n📝 Prompt salvo em: {prompt_file}")
            print("\n🎨 Você pode usar o prompt em:")
            print("  1. Bing Image Creator: https://www.bing.com/create (GRATUITO!)")
            print("  2. DALL-E 3: https://chat.openai.com/")
            print("  3. Leonardo.AI: https://leonardo.ai/")
        print("="*80 + "\n")
        
        # Limpar arquivo temporário
        time.sleep(0.2)
        try:
            if os.path.exists(temp_file):
                os.remove(temp_file)
        except:
            pass
        
        return ai_prompt
        
    except Exception as e:
        print(f"❌ Erro ao recrear: {e}")
        print("💡 A funcionalidade básica de melhorias ainda está disponível")
        
        # Tentar limpar arquivo temporário
        try:
            if temp_file and os.path.exists(temp_file):
                import time
                time.sleep(0.2)
                os.remove(temp_file)
        except:
            pass
        
        return None

while True:
    try:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Espelhar frame
        frame = cv2.flip(frame, 1)
        h, w, _ = frame.shape
        
        # Inicializar canvas se necessário
        if canvas is None:
            canvas = np.zeros((h, w, 3), dtype=np.uint8)
        
        # Converter para RGB para MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Processar detecção de mãos
        results = hands.process(rgb_frame)
        
        # Status padrão
        status_text = "MAO NAO DETECTADA"
        status_color = (0, 0, 255)
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Desenhar landmarks da mão (opcional)
                mp_drawing.draw_landmarks(
                    frame,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=1, circle_radius=1),
                    mp_drawing.DrawingSpec(color=(0, 100, 255), thickness=1)
                )
                
                # Obter landmarks importantes
                landmarks = hand_landmarks.landmark
                
                # Pontas dos dedos
                thumb_tip = landmarks[mp_hands.HandLandmark.THUMB_TIP]
                index_tip = landmarks[mp_hands.HandLandmark.INDEX_FINGER_TIP]
                middle_tip = landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_TIP]
                ring_tip = landmarks[mp_hands.HandLandmark.RING_FINGER_TIP]
                pinky_tip = landmarks[mp_hands.HandLandmark.PINKY_TIP]
                
                # Bases dos dedos (para verificar se estão levantados)
                index_mcp = landmarks[mp_hands.HandLandmark.INDEX_FINGER_MCP]
                middle_mcp = landmarks[mp_hands.HandLandmark.MIDDLE_FINGER_MCP]
                ring_mcp = landmarks[mp_hands.HandLandmark.RING_FINGER_MCP]
                pinky_mcp = landmarks[mp_hands.HandLandmark.PINKY_MCP]
                
                # Verificar quais dedos estão levantados
                index_up = index_tip.y < index_mcp.y
                middle_up = middle_tip.y < middle_mcp.y
                ring_up = ring_tip.y < ring_mcp.y
                pinky_up = pinky_tip.y < pinky_mcp.y
                
                # Converter coordenadas do indicador para pixels
                index_x = int(index_tip.x * w)
                index_y = int(index_tip.y * h)
                
                # Adicionar ao buffer de suavização
                position_buffer.append((index_x, index_y))
                
                # Calcular posição suavizada (média das últimas posições)
                if len(position_buffer) > 0:
                    smooth_x = int(np.mean([pos[0] for pos in position_buffer]))
                    smooth_y = int(np.mean([pos[1] for pos in position_buffer]))
                else:
                    smooth_x, smooth_y = index_x, index_y
                
                # Lógica de controle
                if index_up and not middle_up and not ring_up and not pinky_up:
                    # MODO DESENHO: Apenas indicador levantado
                    drawing_active = True
                    status_text = "DESENHANDO"
                    status_color = (0, 255, 0)
                    
                    # Desenhar círculo na ponta do indicador
                    cv2.circle(frame, (smooth_x, smooth_y), 12, current_color, -1)
                    cv2.circle(frame, (smooth_x, smooth_y), 15, (255, 255, 255), 2)
                    
                    # Desenhar linha se houver ponto anterior (com suavização)
                    if prev_x is not None and prev_y is not None:
                        dist = np.sqrt((smooth_x - prev_x)**2 + (smooth_y - prev_y)**2)
                        if dist < 60:  # Threshold reduzido para linhas mais suaves
                            # Interpolação para linhas mais suaves
                            num_points = max(int(dist / 2), 1)
                            for i in range(num_points):
                                t = i / num_points
                                inter_x = int(prev_x + (smooth_x - prev_x) * t)
                                inter_y = int(prev_y + (smooth_y - prev_y) * t)
                                cv2.circle(canvas, (inter_x, inter_y), brush_thickness // 2, 
                                         current_color, -1)
                    
                    prev_x, prev_y = smooth_x, smooth_y
                    
                elif index_up and middle_up:
                    # MODO NAVEGAÇÃO: Indicador e médio levantados
                    drawing_active = False
                    prev_x, prev_y = None, None
                    position_buffer.clear()
                    status_text = "NAVEGACAO (nao desenha)"
                    status_color = (0, 255, 255)
                    
                    # Marcador diferente
                    cv2.circle(frame, (smooth_x, smooth_y), 8, (0, 255, 255), 2)
                    
                else:
                    # Mão fechada ou outro gesto
                    drawing_active = False
                    prev_x, prev_y = None, None
                    position_buffer.clear()
                    status_text = "ESPERANDO GESTO..."
                    status_color = (255, 165, 0)
        else:
            # Limpar buffer quando mão não detectada
            position_buffer.clear()
        
        # Mostrar status na tela
        cv2.putText(frame, status_text, (10, 50), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, status_color, 3)
        
        # Combinar frame com canvas
        frame_with_drawing = cv2.addWeighted(frame, 0.65, canvas, 0.35, 0)
        
        # Painel de informações
        info_y = h - 100
        cv2.rectangle(frame_with_drawing, (5, info_y - 5), (w - 5, h - 5), (50, 50, 50), -1)
        cv2.rectangle(frame_with_drawing, (5, info_y - 5), (w - 5, h - 5), (200, 200, 200), 2)
        
        ai_status = " IA: Ativa" if ai_available else "IA: Desabilitada"
        cv2.putText(frame_with_drawing, f'Cor: {color_name} | Espessura: {brush_thickness}px | {ai_status}', 
                   (15, info_y + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        ia_gen_status = "ATIVA" if image_gen_available else "OFF"
        cv2.putText(frame_with_drawing, f'Teclado: C=Limpar | S=Salvar | R=GERAR IA ({ia_gen_status})', 
                   (15, info_y + 50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        cv2.putText(frame_with_drawing, 'Gestos: 1 Dedo=Desenha | 2 Dedos=Navega | Cores: 1-6 | +/- Espessura', 
                   (15, info_y + 75), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        
        # Mostrar janelas
        cv2.imshow('Desenho com MediaPipe', frame_with_drawing)
        cv2.imshow('Canvas', canvas)
        
        # Controles de teclado
        key = cv2.waitKey(1) & 0xFF
        
        if key == 27:  # ESC
            break
        elif key == ord('c') or key == ord('C'):
            canvas = np.zeros((h, w, 3), dtype=np.uint8)
            print("✓ Canvas limpo!")
        elif key == ord('s') or key == ord('S'):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"desenho_{timestamp}.png"
            save_canvas(canvas, filename)
        elif key == ord('i') or key == ord('I'):
            if not llm_processing:
                llm_processing = True
                interpret_drawing(canvas)
                llm_processing = False
        elif key == ord('m') or key == ord('M'):
            if not llm_processing:
                llm_processing = True
                improve_drawing(canvas)
                llm_processing = False
        elif key == ord('r') or key == ord('R'):
            if not llm_processing:
                llm_processing = True
                recreate_drawing(canvas)
                llm_processing = False
        elif key == ord('1'):
            current_color = colors['1']
            color_name = "Azul"
            print(f"✓ Cor: {color_name}")
        elif key == ord('2'):
            current_color = colors['2']
            color_name = "Verde"
            print(f"✓ Cor: {color_name}")
        elif key == ord('3'):
            current_color = colors['3']
            color_name = "Vermelho"
            print(f"✓ Cor: {color_name}")
        elif key == ord('4'):
            current_color = colors['4']
            color_name = "Amarelo"
            print(f"✓ Cor: {color_name}")
        elif key == ord('5'):
            current_color = colors['5']
            color_name = "Branco"
            print(f"✓ Cor: {color_name}")
        elif key == ord('6'):
            current_color = colors['6']
            color_name = "Rosa"
            print(f"✓ Cor: {color_name}")
        elif key == ord('+') or key == ord('='):
            brush_thickness = min(brush_thickness + 2, 30)
            print(f"✓ Espessura: {brush_thickness}px")
        elif key == ord('-'):
            brush_thickness = max(brush_thickness - 2, 2)
            print(f"✓ Espessura: {brush_thickness}px")
    
    except KeyboardInterrupt:
        print("\n⚠ Programa interrompido pelo usuário")
        break
    except Exception as e:
        print(f"⚠ Erro no loop principal: {e}")
        continue

# Liberar recursos
print("\n✓ Encerrando aplicação...")
cap.release()
cv2.destroyAllWindows()
hands.close()    
    