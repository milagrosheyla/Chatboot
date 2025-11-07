from flask import Flask, render_template, request, jsonify
from datetime import datetime
import json
import re

app = Flask(__name__)

KNOWLEDGE_BASE = {
    'productos': {
        'title': 'Productos y Especificaciones',
        'questions': [
            {
                'q': '¿Qué productos tecnológicos ofrecen?',
                'a': 'Ofrecemos una amplia gama de productos tecnológicos: laptops, smartphones, tablets, accesorios gaming, componentes de PC, smartwatches, auriculares, y equipos de audio. Todos nuestros productos cuentan con garantía oficial.'
            },
            {
                'q': 'Consultar stock de un producto específico',
                'a': 'stock_query',
                'type': 'special'
            },
            {
                'q': '¿Cuáles son las especificaciones técnicas?',
                'a': 'Cada producto en nuestro sitio web incluye una sección detallada de especificaciones técnicas. Encontrarás información sobre procesador, memoria RAM, almacenamiento, pantalla, batería y más. ¿Hay algún producto específico del que necesites información?'
            },
            {
                'q': '¿Ofrecen garantía en los productos?',
                'a': 'Sí, todos nuestros productos cuentan con garantía oficial del fabricante que varía entre 1 y 3 años según el producto. Además, ofrecemos garantía extendida opcional al momento de la compra.'
            }
        ]
    },
    'pagos': {
        'title': 'Métodos de Pago',
        'questions': [
            {
                'q': '¿Qué métodos de pago aceptan?',
                'a': 'Aceptamos: Tarjetas de crédito/débito (Visa, Mastercard, American Express), transferencias bancarias, pagos en efectivo contra entrega, y billeteras digitales (Yape, Plin, PayPal). Todos los pagos son 100% seguros.'
            },
            {
                'q': '¿Puedo pagar en cuotas?',
                'a': 'Sí, ofrecemos planes de financiamiento sin intereses de 3, 6, 9 y 12 cuotas con tarjetas de crédito participantes. El plan disponible se muestra al momento del checkout según tu tarjeta.'
            },
            {
                'q': '¿Es seguro pagar en línea?',
                'a': 'Absolutamente. Utilizamos encriptación SSL de 256 bits y cumplimos con los estándares PCI-DSS. Nunca almacenamos información completa de tarjetas. Tus datos están protegidos.'
            },
            {
                'q': '¿Emiten factura o boleta?',
                'a': 'Sí, emitimos tanto boletas como facturas electrónicas. Puedes seleccionar el tipo de comprobante durante el proceso de compra. Las facturas requieren tu RUC y razón social.'
            }
        ]
    },
    'envios': {
        'title': 'Envíos y Entregas',
        'questions': [
            {
                'q': '¿Cuánto tiempo tarda el envío?',
                'a': 'Los tiempos de entrega son: Lima Metropolitana 24-48 horas, provincias 3-5 días hábiles. Ofrecemos envío express en Lima (entrega el mismo día) por un costo adicional.'
            },
            {
                'q': '¿Cuál es el costo de envío?',
                'a': 'Envío gratis en compras mayores a S/199. Para montos menores: Lima S/15, provincias desde S/20. El costo exacto se calcula según tu ubicación en el checkout.'
            },
            {
                'q': '¿Puedo rastrear mi pedido?',
                'a': 'Sí, una vez que tu pedido sea despachado, recibirás un código de rastreo por email y SMS. Podrás seguir tu envío en tiempo real desde nuestra sección "Mis Pedidos".'
            },
            {
                'q': '¿Hacen entregas los fines de semana?',
                'a': 'Sí, realizamos entregas de lunes a sábado. Los envíos express en Lima incluyen entregas los domingos bajo solicitud especial con cargo adicional.'
            }
        ]
    },
    'soporte': {
        'title': 'Soporte Técnico',
        'questions': [
            {
                'q': '¿Cómo puedo devolver un producto?',
                'a': 'Tienes 30 días para devolver productos sin abrir. El proceso: 1) Solicita devolución en "Mis Pedidos", 2) Imprime guía de retorno, 3) Empaca el producto en su caja original, 4) Agenda recojo. Reembolso en 5-7 días.'
            },
            {
                'q': '¿Qué hago si mi producto llega defectuoso?',
                'a': 'Contacta a soporte inmediatamente al 01-7001234 o soporte@innovventas.com. Gestionaremos el cambio o reparación bajo garantía sin costo. Enviamos el reemplazo en 24-48 horas.'
            },
            {
                'q': '¿Ofrecen soporte post-venta?',
                'a': 'Sí, nuestro equipo de soporte técnico está disponible de lunes a viernes 9am-7pm, sábados 9am-1pm. Contáctanos por chat, email, teléfono o WhatsApp para asistencia.'
            },
            {
                'q': '¿Puedo cambiar mi producto por otro?',
                'a': 'Sí, puedes cambiar tu producto dentro de los primeros 15 días si no está satisfecho, siempre que esté sin usar y en su empaque original. Aplica diferencia de precio si corresponde.'
            }
        ]
    }
}

INVENTORY = {
    'laptop': {
        'name': 'Laptop Dell Inspiron 15',
        'stock': 15,
        'price': 'S/ 2,499',
        'specs': 'Intel Core i5, 8GB RAM, 512GB SSD'
    },
    'laptop hp': {
        'name': 'Laptop HP Pavilion',
        'stock': 8,
        'price': 'S/ 2,799',
        'specs': 'Intel Core i7, 16GB RAM, 1TB SSD'
    },
    'laptop lenovo': {
        'name': 'Laptop Lenovo ThinkPad',
        'stock': 0,
        'price': 'S/ 3,299',
        'specs': 'Intel Core i7, 16GB RAM, 512GB SSD'
    },
    'iphone': {
        'name': 'iPhone 15 Pro',
        'stock': 25,
        'price': 'S/ 5,499',
        'specs': '256GB, A17 Pro chip, Cámara 48MP'
    },
    'samsung': {
        'name': 'Samsung Galaxy S24',
        'stock': 12,
        'price': 'S/ 4,299',
        'specs': '256GB, Snapdragon 8 Gen 3'
    },
    'auriculares': {
        'name': 'Auriculares Sony WH-1000XM5',
        'stock': 30,
        'price': 'S/ 1,499',
        'specs': 'Cancelación de ruido, 30h batería'
    },
    'mouse': {
        'name': 'Mouse Logitech MX Master 3',
        'stock': 45,
        'price': 'S/ 399',
        'specs': 'Inalámbrico, ergonómico, 7 botones'
    },
    'teclado': {
        'name': 'Teclado Mecánico Corsair K70',
        'stock': 20,
        'price': 'S/ 599',
        'specs': 'RGB, Cherry MX Red, USB-C'
    },
    'monitor': {
        'name': 'Monitor LG UltraWide 34"',
        'stock': 5,
        'price': 'S/ 1,899',
        'specs': '3440x1440, 144Hz, IPS'
    },
    'tablet': {
        'name': 'iPad Air',
        'stock': 18,
        'price': 'S/ 2,999',
        'specs': '256GB, M1 chip, 10.9 pulgadas'
    }
}

metrics = {
    'total_conversations': 0,
    'total_messages': 0,
    'conversations_completed': 0,
    'stock_queries': 0,
    'category_interactions': {
        'productos': 0,
        'pagos': 0,
        'envios': 0,
        'soporte': 0
    }
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Obtiene todas las categorías disponibles"""
    categories = []
    for key, value in KNOWLEDGE_BASE.items():
        categories.append({
            'id': key,
            'title': value['title']
        })
    return jsonify(categories)

@app.route('/api/questions/<category>', methods=['GET'])
def get_questions(category):
    """Obtiene las preguntas de una categoría específica"""
    if category in KNOWLEDGE_BASE:
        metrics['category_interactions'][category] += 1
        return jsonify(KNOWLEDGE_BASE[category]['questions'])
    return jsonify({'error': 'Categoría no encontrada'}), 404

@app.route('/api/answer', methods=['POST'])
def get_answer():
    """Procesa preguntas y devuelve respuestas"""
    data = request.json
    category = data.get('category')
    question_index = data.get('question_index')
    
    metrics['total_messages'] += 1
    
    if category in KNOWLEDGE_BASE:
        questions = KNOWLEDGE_BASE[category]['questions']
        if 0 <= question_index < len(questions):
            question = questions[question_index]
            
            if question.get('type') == 'special' and question['a'] == 'stock_query':
                return jsonify({
                    'answer': 'stock_query',
                    'type': 'special',
                    'timestamp': datetime.now().isoformat()
                })
            
            return jsonify({
                'answer': questions[question_index]['a'],
                'timestamp': datetime.now().isoformat()
            })
    
    return jsonify({
        'answer': 'Lo siento, no pude encontrar una respuesta. Por favor, contacta a nuestro equipo de soporte en soporte@innovventas.com o al 01-7001234.',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/check_stock', methods=['POST'])
def check_stock():
    """Consulta el stock de un producto específico"""
    data = request.json
    product_query = data.get('product', '').lower().strip()
    
    metrics['total_messages'] += 1
    metrics['stock_queries'] += 1
    
    found_product = None
    for key, product in INVENTORY.items():
        if key in product_query or product_query in key:
            found_product = product
            break
    
    if found_product:
        if found_product['stock'] > 0:
            response = f"✅ ¡Buenas noticias! Tenemos stock disponible de {found_product['name']}.\n\n📦 Stock disponible: {found_product['stock']} unidades\n💰 Precio: {found_product['price']}\n📋 Especificaciones: {found_product['specs']}\n\n¿Te gustaría agregarlo al carrito?"
        else:
            response = f"❌ Lo sentimos, {found_product['name']} está agotado actualmente.\n\n💰 Precio: {found_product['price']}\n📋 Especificaciones: {found_product['specs']}\n\n📧 ¿Deseas que te notifiquemos cuando vuelva a estar disponible?"
    else:
        available_products = [p['name'] for p in INVENTORY.values() if p['stock'] > 0]
        products_list = ', '.join(available_products[:5])
        response = f"🔍 No encontré exactamente '{product_query}' en nuestro sistema.\n\nAlgunos productos disponibles que podrían interesarte:\n{products_list}\n\n¿Podrías especificar mejor el producto que buscas?"
    
    return jsonify({
        'answer': response,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/custom_message', methods=['POST'])
def custom_message():
    """Procesa mensajes personalizados del usuario"""
    data = request.json
    message = data.get('message', '').lower()
    
    metrics['total_messages'] += 1
    
    keywords = {
        'producto': 'productos',
        'laptop': 'productos',
        'celular': 'productos',
        'pago': 'pagos',
        'tarjeta': 'pagos',
        'envío': 'envios',
        'entrega': 'envios',
        'soporte': 'soporte',
        'garantía': 'soporte'
    }
    
    suggested_category = None
    for keyword, category in keywords.items():
        if keyword in message:
            suggested_category = category
            break
    
    response = {
        'answer': 'Gracias por tu mensaje. Para brindarte la mejor asistencia, por favor selecciona una de las opciones disponibles.',
        'suggested_category': suggested_category,
        'timestamp': datetime.now().isoformat()
    }
    
    return jsonify(response)

@app.route('/api/end_conversation', methods=['POST'])
def end_conversation():
    """Finaliza la conversación y registra métricas"""
    metrics['conversations_completed'] += 1
    
    return jsonify({
        'status': 'ok',
        'message': '¡Gracias por usar InnovVentas! Esperamos haberte ayudado. 👋',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/metrics', methods=['GET'])
def get_metrics():
    """Obtiene las métricas del chatbot"""
    return jsonify(metrics)

@app.route('/api/start_conversation', methods=['POST'])
def start_conversation():
    """Registra el inicio de una nueva conversación"""
    metrics['total_conversations'] += 1
    return jsonify({'status': 'ok', 'conversation_id': metrics['total_conversations']})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)