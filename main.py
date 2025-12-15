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

load_dotenv()

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
ai_available = bool(OPENAI_API_KEY and OPENAI_API_KEY != "sua_chave_aqui")

if ai_available:
    print("✓ OpenAI configurada!")
else:
    print("⚠ OpenAI não configurada. Configure OPENAI_API_KEY no .env")

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.8,
    min_tracking_confidence=0.8,
    model_complexity=1
)

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

canvas = None
prev_x, prev_y = None, None
drawing_active = False
position_buffer = deque(maxlen=5)

colors = {
    '1': (255, 0, 0),
    '2': (0, 255, 0),
    '3': (0, 0, 255),
    '4': (0, 255, 255),
    '5': (255, 255, 255),
    '6': (255, 0, 255),
}
current_color = colors['2']
color_name = "Verde"
brush_thickness = 8
llm_processing = False

print("=" * 80)
print("DESENHO INTELIGENTE COM IA (MediaPipe + OpenAI)")
print("=" * 80)
print("Gestos: 1 Dedo=Desenha | 2 Dedos=Navega")
print("Teclas: C=Limpar | S=Salvar | R=Gerar IA | 1-6=Cores | +/-=Espessura | ESC=Sair")
print("=" * 80)
print("✅ DALL-E 3 ativo" if ai_available else "⚠ Configure OPENAI_API_KEY no .env")
print("=" * 80)

def save_canvas(canvas, filename="drawing.png"):
    cv2.imwrite(filename, canvas)
    print(f"✓ Desenho salvo: {filename}")
    return filename



def recreate_drawing(canvas):
    if not ai_available:
        print("⚠ Configure OPENAI_API_KEY no .env")
        return None
    
    if np.sum(canvas) == 0:
        print("⚠ Canvas vazio! Desenhe algo primeiro.")
        return None
    
    import time
    temp_file = f"temp_recreate_{int(time.time())}.png"
    
    try:
        print("\n🎨 Gerando imagem com IA...")
        cv2.imwrite(temp_file, canvas)
        time.sleep(0.1)
        
        print("   1/2 - 🤖 Analisando desenho...")
        
        import base64
        
        with open(temp_file, "rb") as image_file:
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        
        try:
            from openai import OpenAI
        except ImportError:
            import subprocess
            subprocess.check_call([r'.\env310\Scripts\pip.exe', 'install', 'openai'])
            from openai import OpenAI
        
        client = OpenAI(api_key=OPENAI_API_KEY)
        
        vision_prompt = "Descreva este desenho em uma frase: que objeto é, cores usadas e características principais."

        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "text", "text": vision_prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{image_data}", "detail": "low"}}
                    ]
                }],
                max_tokens=300
            )
            
            description = response.choices[0].message.content.strip()
            print(f"      ✓ {description[:60]}...")
            
            ai_prompt = f"Professional illustration of: {description}. Clean, polished artwork with natural textures, soft lighting, modern digital illustration style."
            ai_prompt_pt = f"Ilustração profissional: {description}"
            
        except Exception as vision_err:
            print(f"      ⚠ Erro: {vision_err}")
            
            ai_prompt = "Professional illustration from hand-drawn sketch. Polished artwork with natural textures, soft lighting, modern digital style."
            ai_prompt_pt = "Ilustração profissional baseada em desenho"
        
        print("\n   2/2 - 🎨 Gerando com DALL-E 3 (10-30s)...")
        
        generated_image = None
        if ai_available:
            try:
                
                response = client.images.generate(
                    model="dall-e-3",
                    prompt=ai_prompt,
                    size="1024x1024",
                    quality="standard",
                    n=1
                )
                
                img_response = requests.get(response.data[0].url, timeout=30)
                if img_response.status_code == 200:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    generated_image = Image.open(io.BytesIO(img_response.content))
                    generated_image.save(f"ia_gerada_{timestamp}.png")
                    
                    img_cv = cv2.cvtColor(np.array(generated_image), cv2.COLOR_RGB2BGR)
                    h, w = canvas.shape[:2]
                    img_cv_resized = cv2.resize(img_cv, (w, h))
                    
                    comparison = np.zeros((h, w * 2, 3), dtype=np.uint8)
                    comparison[:, :w] = canvas if len(canvas.shape) == 3 else cv2.cvtColor(canvas, cv2.COLOR_GRAY2BGR)
                    comparison[:, w:] = img_cv_resized
                    
                    cv2.putText(comparison, 'SEU DESENHO', (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
                    cv2.putText(comparison, 'IA RECRIADA', (w + 20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
                    cv2.imwrite(f"comparacao_{timestamp}.png", comparison)
                    
                    print(f"      ✓ Sucesso!")
                else:
                    generated_image = None
                    
            except Exception as e:
                error_msg = str(e).lower()
                if 'unauthorized' in error_msg or '401' in error_msg:
                    print("      ❌ API Key inválida - Verifique .env")
                elif 'quota' in error_msg or 'billing' in error_msg:
                    print("      ❌ Sem créditos OpenAI")
                else:
                    print(f"      ❌ Erro: {e}")
                generated_image = None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        prompt_file = f"prompt_ia_{timestamp}.txt"
        
        with open(prompt_file, 'w', encoding='utf-8') as f:
            f.write(f"PROMPT IA\n{'='*60}\n\n{ai_prompt}\n\nPT: {ai_prompt_pt}\n")
            if generated_image:
                f.write(f"\nImagem: ia_gerada_{timestamp}.png\n")
        
        print("\n" + "="*60)
        if generated_image:
            print(f"✨ Sucesso! Arquivos: ia_gerada_{timestamp}.png | comparacao_{timestamp}.png")
        else:
            print(f"📝 Prompt salvo: {prompt_file}")
        print("="*60 + "\n")
        
        return ai_prompt
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return None
    finally:
        try:
            time.sleep(0.2)
            if os.path.exists(temp_file):
                os.remove(temp_file)
        except:
            pass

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
        
        status_text, status_color = "MAO NAO DETECTADA", (0, 0, 255)
        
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
        
        cv2.putText(frame, status_text, (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, status_color, 3)
        
        # Combinar frame com canvas
        frame_with_drawing = cv2.addWeighted(frame, 0.65, canvas, 0.35, 0)
        
        info_y = h - 100
        cv2.rectangle(frame_with_drawing, (5, info_y - 5), (w - 5, h - 5), (50, 50, 50), -1)
        cv2.rectangle(frame_with_drawing, (5, info_y - 5), (w - 5, h - 5), (200, 200, 200), 2)
        
        ai_status = "ON" if ai_available else "OFF"
        cv2.putText(frame_with_drawing, f'{color_name} | {brush_thickness}px | IA:{ai_status}', 
                   (15, info_y + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(frame_with_drawing, 'C=Limpar | S=Salvar | R=Gerar IA | 1-6=Cores | +/-=Espessura', 
                   (15, info_y + 50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (200, 200, 200), 1)
        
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
            save_canvas(canvas, f"desenho_{timestamp}.png")
        elif key == ord('r') or key == ord('R'):
            if not llm_processing:
                llm_processing = True
                recreate_drawing(canvas)
                llm_processing = False
        elif key in [ord('1'), ord('2'), ord('3'), ord('4'), ord('5'), ord('6')]:
            color_map = {'1': 'Azul', '2': 'Verde', '3': 'Vermelho', '4': 'Amarelo', '5': 'Branco', '6': 'Rosa'}
            current_color = colors[chr(key)]
            color_name = color_map[chr(key)]
            print(f"✓ Cor: {color_name}")
        elif key in [ord('+'), ord('=')]:
            brush_thickness = min(brush_thickness + 2, 30)
            print(f"✓ {brush_thickness}px")
        elif key == ord('-'):
            brush_thickness = max(brush_thickness - 2, 2)
            print(f"✓ {brush_thickness}px")
    
    except KeyboardInterrupt:
        break
    except Exception as e:
        print(f"⚠ Erro: {e}")
        continue

print("\n✓ Encerrando...")
cap.release()
cv2.destroyAllWindows()
hands.close()    
    