"""
Agente de streaming simple que demuestra:
- Streaming de mensajes con chunks progresivos
- Conversaciones multi-turno con estado
- TaskStatusUpdateEvent y TaskArtifactUpdateEvent
"""
import asyncio
from typing import AsyncIterator, Dict, Any


class StreamingAgent:
    """Agente que procesa mensajes con streaming y mantiene contexto."""
    
    def __init__(self):
        self.conversations: Dict[str, list] = {}  # contextId -> messages
    
    async def stream_response(
        self, 
        query: str, 
        context_id: str
    ) -> AsyncIterator[Dict[str, Any]]:
        """
        Genera respuestas en streaming con diferentes tipos de eventos.
        
        Args:
            query: Pregunta del usuario
            context_id: ID del contexto de conversación
            
        Yields:
            Diccionarios con tipo de evento y contenido
        """
        # Guardar en historial
        if context_id not in self.conversations:
            self.conversations[context_id] = []
        self.conversations[context_id].append({'role': 'user', 'text': query})
        
        query_lower = query.lower()
        
        # Caso 1: Pregunta incompleta - Requiere input del usuario
        if self._needs_clarification(query_lower):
            yield {
                'type': 'status',
                'state': 'input_required',
                'content': self._get_clarification_question(query_lower),
                'is_final': True
            }
            return
        
        # Caso 2: Pregunta completa - Procesar con streaming
        
        # Status update 1: Comenzando
        yield {
            'type': 'status',
            'state': 'working',
            'content': '🔍 Analizando tu pregunta...',
            'is_final': False
        }
        await asyncio.sleep(0.5)
        
        # Status update 2: Procesando
        yield {
            'type': 'status',
            'state': 'working',
            'content': '💭 Pensando en la respuesta...',
            'is_final': False
        }
        await asyncio.sleep(0.5)
        
        # Generar respuesta en chunks
        response_text = self._generate_response(query_lower, context_id)
        words = response_text.split()
        
        # Enviar palabras en chunks (simular typing)
        chunk_size = 3
        for i in range(0, len(words), chunk_size):
            chunk = ' '.join(words[i:i+chunk_size]) + ' '
            yield {
                'type': 'artifact_chunk',
                'content': chunk,
                'is_final': False
            }
            await asyncio.sleep(0.2)
        
        # Guardar respuesta en historial
        self.conversations[context_id].append({
            'role': 'assistant', 
            'text': response_text
        })
        
        # Artifact final completo
        yield {
            'type': 'artifact',
            'content': response_text,
            'name': 'response',
            'is_final': False
        }
        
        # Status final: Completado
        yield {
            'type': 'status',
            'state': 'completed',
            'content': '✅ Respuesta completada',
            'is_final': True
        }
    
    def _needs_clarification(self, query: str) -> bool:
        """Determina si la pregunta necesita aclaración."""
        incomplete_patterns = [
            'cuánto es',
            'cuanto es', 
            'convierte',
            'convertir',
            'cambio de'
        ]
        
        # Si menciona "es" pero no especifica moneda destino
        if any(pattern in query for pattern in incomplete_patterns):
            if not any(curr in query for curr in ['euro', 'dolar', 'libra', 'yen', 'peso']):
                return True
        
        return False
    
    def _get_clarification_question(self, query: str) -> str:
        """Genera pregunta de aclaración."""
        if 'cuánto' in query or 'cuanto' in query:
            return "¿A qué moneda te gustaría convertir? (Por ejemplo: euros, dólares, libras)"
        if 'convierte' in query or 'convertir' in query:
            return "¿A qué moneda quieres convertir? Especifica la moneda destino."
        return "¿Podrías darme más detalles? Necesito saber la moneda de origen y destino."
    
    def _generate_response(self, query: str, context_id: str) -> str:
        """Genera respuesta basada en la consulta y el contexto."""
        # Obtener historial
        history = self.conversations.get(context_id, [])
        
        # Respuestas basadas en patrones
        if 'hola' in query or 'buenos' in query:
            return (
                f"¡Hola! 👋 Soy un agente de streaming. "
                f"Puedo ayudarte con conversiones de moneda y mantener conversaciones multi-turno. "
                f"Llevas {len(history)} mensajes en esta conversación."
            )
        
        if 'historial' in query or 'conversación' in query:
            if len(history) <= 2:
                return "Esta es nuestra primera interacción en esta conversación."
            else:
                return (
                    f"📜 Has enviado {len([m for m in history if m['role'] == 'user'])} mensajes "
                    f"y yo he respondido {len([m for m in history if m['role'] == 'assistant'])} veces "
                    f"en esta conversación."
                )
        
        if any(word in query for word in ['euro', 'dolar', 'libra', 'yen', 'peso']):
            # Extraer números
            import re
            numbers = re.findall(r'\d+\.?\d*', query)
            amount = numbers[0] if numbers else "100"
            
            # Simulación de conversión
            if 'euro' in query:
                result = float(amount) * 1.1
                return (
                    f"💱 Conversión completada:\n"
                    f"{amount} USD = {result:.2f} EUR\n"
                    f"(Tasa simulada: 1 USD = 1.10 EUR)"
                )
            elif 'dolar' in query or 'dólar' in query:
                result = float(amount) * 0.91
                return (
                    f"💱 Conversión completada:\n"
                    f"{amount} EUR = {result:.2f} USD\n"
                    f"(Tasa simulada: 1 EUR = 0.91 USD)"
                )
        
        # Respuesta genérica con contexto
        return (
            f"📝 He recibido tu mensaje: '{query}'\n\n"
            f"Puedo ayudarte con:\n"
            f"• Conversiones de moneda (ej: 'convierte 100 dólares a euros')\n"
            f"• Ver el historial de conversación\n"
            f"• Mantener contexto entre mensajes\n\n"
            f"Esta es la interacción #{len(history)//2 + 1} en nuestro contexto actual."
        )
    
    def get_conversation_history(self, context_id: str) -> list:
        """Obtiene el historial de una conversación."""
        return self.conversations.get(context_id, [])
