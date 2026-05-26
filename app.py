# ==============================
# IMPORTACIONES
# ==============================

import logging
from dotenv import load_dotenv
from flask import Flask, render_template, session, redirect, request
from db import get_connection
import bcrypt
from email_utils import init_mail, send_welcome_email

# ==============================
# CREAR APP
# ==============================

load_dotenv()

app = Flask(__name__)
app.secret_key = "clave_secreta_sulpaa"
init_mail(app)

# ==============================
# CONTADOR CARRITO
# ==============================

@app.context_processor
def contar_carrito():

    total = 0

    if 'carrito' in session:
        for item in session['carrito'].values():
            total += item['cantidad']

    return dict(contador_carrito=total)

# ==============================
# INICIO
# ==============================

@app.route('/')
def inicio():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Traer productos (puedes limitar a 3)
    cursor.execute("SELECT * FROM productos LIMIT 3")
    productos = cursor.fetchall()

    return render_template('index.html', productos=productos)

# ==============================
# TIENDA
# ==============================

@app.route('/tienda')
def tienda():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()

    return render_template('tienda.html', productos=productos)

# ==============================
# AGREGAR CARRITO
# ==============================

@app.route('/agregar/<int:id>')
def agregar(id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM productos WHERE id=%s", (id,))
    producto = cursor.fetchone()

    if producto['stock'] <= 0:
        return "❌ Sin stock"

    if 'carrito' not in session:
        session['carrito'] = {}

    carrito = session['carrito']

    if str(id) in carrito:

        if carrito[str(id)]['cantidad'] >= producto['stock']:
            return "❌ Stock máximo alcanzado"

        carrito[str(id)]['cantidad'] += 1

    else:
        carrito[str(id)] = {
            "nombre": producto['nombre'],
            "precio": float(producto['precio']),
            "imagen": producto['imagen'],
            "cantidad": 1
        }

    session['carrito'] = carrito

    return redirect('/tienda')

# ==============================
# CARRITO
# ==============================

@app.route('/carrito')
def carrito():
    return render_template('carrito.html', carrito=session.get('carrito', {}))

# ==============================
# AUMENTAR
# ==============================

@app.route('/aumentar/<id>')
def aumentar(id):

    carrito = session.get('carrito', {})

    if id in carrito:
        carrito[id]['cantidad'] += 1

    session['carrito'] = carrito

    return redirect('/carrito')

# ==============================
# DISMINUIR
# ==============================

@app.route('/disminuir/<id>')
def disminuir(id):

    carrito = session.get('carrito', {})

    if id in carrito:
        carrito[id]['cantidad'] -= 1

        if carrito[id]['cantidad'] <= 0:
            carrito.pop(id)

    session['carrito'] = carrito

    return redirect('/carrito')

# ==============================
# ELIMINAR
# ==============================

@app.route('/eliminar/<id>')
def eliminar(id):

    carrito = session.get('carrito', {})

    if id in carrito:
        carrito.pop(id)

    session['carrito'] = carrito

    return redirect('/carrito')

# ==============================
# CHECKOUT
# ==============================

@app.route('/checkout')
def checkout():

    if 'usuario' not in session:
        return redirect('/login')

    usuario_id = session['usuario']['id']

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM usuarios WHERE id=%s", (usuario_id,))
    usuario = cursor.fetchone()

    return render_template('checkout.html', usuario=usuario)


# ==============================
# PROCESAR COMPRA
# ==============================

@app.route('/procesar_compra', methods=['POST'])
def procesar_compra():

    if 'usuario' not in session:
        return redirect('/login')

    usuario_id = session['usuario']['id']
    comprobante = request.form['comprobante']
    tipo_entrega = request.form['tipo_entrega']
    direccion = request.form.get('direccion')
    metodo_pago = request.form['metodo_pago']

    carrito = session.get('carrito', {})

    if not carrito:
        return "❌ Carrito vacío"

    total = sum(item['precio'] * item['cantidad'] for item in carrito.values())

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # =========================
    # VALIDAR STOCK
    # =========================
    for id, item in carrito.items():
        cursor.execute("SELECT stock FROM productos WHERE id=%s", (id,))
        prod = cursor.fetchone()

        if not prod or prod['stock'] < item['cantidad']:
            return f"❌ Stock insuficiente para {item['nombre']}"

    # =========================
    # ESTADO DE PAGO
    # =========================
    if metodo_pago == "efectivo":
        estado_pago = "Pendiente"
    else:
        estado_pago = "Pagado"

    # =========================
    # GUARDAR PEDIDO
    # =========================
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO pedidos 
        (usuario_id, comprobante, tipo_entrega, direccion, metodo_pago, total, pago)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (usuario_id, comprobante, tipo_entrega, direccion, metodo_pago, total, estado_pago))

    #  OBTENER ID DEL PEDIDO (CLAVE)
    pedido_id = cursor.lastrowid

    # =========================
    # GUARDAR DETALLE DEL PEDIDO 
    # =========================
    for id, item in carrito.items():
        cursor.execute("""
            INSERT INTO detalle_pedido (pedido_id, producto_id, cantidad)
            VALUES (%s, %s, %s)
        """, (pedido_id, id, item['cantidad']))

    conn.commit()

    # =========================
    # DESCONTAR STOCK
    # =========================
    for id, item in carrito.items():
        cursor.execute("""
            UPDATE productos 
            SET stock = stock - %s
            WHERE id = %s
        """, (item['cantidad'], id))

    conn.commit()

    # =========================
    # LIMPIAR CARRITO
    # =========================
    session.pop('carrito', None)

    return redirect('/mis_pedidos?ok=1')

# ==============================
# MIS PEDIDOS
# ==============================

@app.route('/mis_pedidos')
def mis_pedidos():

    if 'usuario' not in session:
        return redirect('/login')

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM pedidos 
        WHERE usuario_id = %s 
        ORDER BY fecha DESC
    """, (session['usuario']['id'],))

    pedidos = cursor.fetchall()

    return render_template('mis_pedidos.html', pedidos=pedidos)

# ==============================
# PERFIL DE USUARIO
# ==============================

@app.route('/perfil')
def perfil():

    # 🔐 Validar login
    if 'usuario' not in session:
        return redirect('/login')

    usuario_id = session['usuario']['id']

    # 🔗 Conexión
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # 📦 Obtener datos del usuario
    cursor.execute("SELECT * FROM usuarios WHERE id = %s", (usuario_id,))
    usuario = cursor.fetchone()

    return render_template('perfil.html', usuario=usuario)


# ==============================
# EDITAR PERFIL
# ==============================
@app.route('/editar_perfil', methods=['GET', 'POST'])
def editar_perfil():

    if 'usuario' not in session:
        return redirect('/login')

    usuario_id = session['usuario']['id']

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':

        tipo_cliente = request.form.get('tipo_cliente')
        dni = request.form.get('dni')
        ruc = request.form.get('ruc')

        nombre = request.form.get('nombre')
        apellido_paterno = request.form.get('apellido_paterno')
        apellido_materno = request.form.get('apellido_materno')
        razon_social = request.form.get('razon_social')

        correo = request.form.get('correo')
        direccion = request.form.get('direccion')

        # ================= PERSONA =================
        if tipo_cliente == "natural":

            cursor.execute("""
                UPDATE usuarios
                SET nombre=%s,
                    apellido_paterno=%s,
                    apellido_materno=%s,
                    correo=%s,
                    direccion=%s,
                    tipo_cliente=%s,
                    dni=%s
                WHERE id=%s
            """, (
                nombre,
                apellido_paterno,
                apellido_materno,
                correo,
                direccion,
                tipo_cliente,
                dni,
                usuario_id
            ))

        # ================= EMPRESA =================
        else:

            cursor.execute("""
                UPDATE usuarios
                SET correo=%s,
                    direccion=%s,
                    tipo_cliente=%s,
                    ruc=%s,
                    razon_social=%s
                WHERE id=%s
            """, (
                correo,
                direccion,
                tipo_cliente,
                ruc,
                razon_social,
                usuario_id
            ))

        conn.commit()

        # Actualizar sesión
        session['usuario']['nombre'] = nombre if tipo_cliente == "natural" else razon_social
        session['usuario']['correo'] = correo

        return redirect('/perfil')

    # ================= MOSTRAR DATOS =================
    cursor.execute("SELECT * FROM usuarios WHERE id=%s", (usuario_id,))
    usuario = cursor.fetchone()

    return render_template('editar_perfil.html', usuario=usuario)

# ==============================
# REGISTRO
# ==============================

@app.route('/registro', methods=['GET', 'POST'])
def registro():

    mensaje = None

    if request.method == 'POST':

        nombre = request.form['nombre']
        apellido_paterno = request.form['apellido_paterno']
        apellido_materno = request.form['apellido_materno']
        correo = request.form['correo']
        direccion = request.form['direccion']
        password = request.form['password']

        # 🔐 Encriptar contraseña

        password_encriptado = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

        conn = get_connection()
        cursor = conn.cursor(buffered=True)

        try:
            cursor.execute("""
                INSERT INTO usuarios (nombre, apellido_paterno, apellido_materno, correo, direccion, password)
                VALUES (%s, %s, %s, %s,%s, %s)
            """, (nombre, apellido_paterno, apellido_materno, correo, direccion, password_encriptado))

            conn.commit()

            cursor.execute("SELECT id FROM usuarios WHERE correo = %s", (correo,))
            usuario_id = cursor.fetchone()[0]

            try:
                send_welcome_email(correo, nombre, usuario_id)
            except Exception as e:
                logging.error(f"Error al enviar email de bienvenida a {correo}: {e}")

            return redirect('/login')

        except:
            mensaje = "El correo ya está registrado"

    return render_template('registro.html', mensaje=mensaje)


# ==============================
# LOGIN
# ==============================

@app.route('/login', methods=['GET','POST'])
def login():

    mensaje = None

    if request.method == 'POST':

        correo = request.form['correo']
        password = request.form['password']

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("SELECT * FROM usuarios WHERE correo=%s",(correo,))
        usuario = cursor.fetchone()

        if usuario and bcrypt.checkpw(password.encode(), usuario['password'].encode()):
            session['usuario'] = {
                "id": usuario['id'],
                "nombre": usuario['nombre'],
                "rol": usuario['rol']
            }
            return redirect('/')
        else:
            mensaje = "❌ Datos incorrectos"

    return render_template('login.html', mensaje=mensaje)

# ==============================
# LOGOUT
# ==============================

@app.route('/logout')
def logout():
    session.pop('usuario', None)
    return redirect('/')

# ==============================
# ADMIN PANEL
# ==============================

@app.route('/admin')
def admin():

    if 'usuario' not in session or session['usuario']['rol'] != 'admin':
        return redirect('/login')

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    # =========================
    # TOTAL VENTAS
    # =========================
    cursor.execute("SELECT SUM(total) as total_ventas FROM pedidos")
    ventas = cursor.fetchone()['total_ventas'] or 0

    # =========================
    # TOTAL PEDIDOS
    # =========================
    cursor.execute("SELECT COUNT(*) as total_pedidos FROM pedidos")
    pedidos = cursor.fetchone()['total_pedidos']

    # =========================
    # TOTAL CLIENTES
    # =========================
    cursor.execute("SELECT COUNT(*) as total_clientes FROM usuarios WHERE rol='cliente'")
    clientes = cursor.fetchone()['total_clientes']

    # =========================
    # STOCK BAJO
    # =========================
    cursor.execute("SELECT COUNT(*) as stock_bajo FROM productos WHERE stock <= 5")
    stock_bajo = cursor.fetchone()['stock_bajo']

    # =========================
    # PRODUCTOS MÁS VENDIDOS
    # =========================
    cursor.execute("""
        SELECT pr.nombre, SUM(dp.cantidad) as total_vendidos
        FROM detalle_pedido dp
        JOIN productos pr ON dp.producto_id = pr.id
        GROUP BY dp.producto_id
        ORDER BY total_vendidos DESC
        LIMIT 5
    """)
    productos_top = cursor.fetchall()

    # =========================
    # ÚLTIMOS PEDIDOS
    # =========================
    cursor.execute("""
        SELECT p.total, p.estado, u.nombre
        FROM pedidos p
        JOIN usuarios u ON p.usuario_id = u.id
        ORDER BY p.fecha DESC
        LIMIT 5
    """)
    ultimos_pedidos = cursor.fetchall()

    # =========================
    # VENTAS POR DÍA (CLAVE 🔥)
    # =========================
    cursor.execute("""
        SELECT DATE(fecha) as fecha, SUM(total) as total
        FROM pedidos
        GROUP BY DATE(fecha)
        ORDER BY fecha ASC
    """)
    ventas_por_dia = cursor.fetchall()

    return render_template(
        'admin.html',
        ventas=ventas,
        pedidos=pedidos,
        clientes=clientes,
        stock_bajo=stock_bajo,
        productos_top=productos_top,
        ultimos_pedidos=ultimos_pedidos,
        ventas_por_dia=ventas_por_dia   # 🔥 ESTA LÍNEA ES LA CLAVE
    )
# ==============================
# ADMIN PRODUCTOS
# ==============================

@app.route('/admin/productos')
def admin_productos():

    if 'usuario' not in session or session['usuario']['rol'] != 'admin':
        return redirect('/login')

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()

    return render_template('admin_productos.html', productos=productos)

# ==============================
# EDITAR PRODUCTO (FORM)
# ==============================

@app.route('/admin/editar_producto/<int:id>')
def editar_producto(id):

    if 'usuario' not in session or session['usuario']['rol'] != 'admin':
        return redirect('/login')

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM productos WHERE id=%s",(id,))
    producto = cursor.fetchone()

    return render_template('editar_producto.html', producto=producto)

# ==============================
# ACTUALIZAR PRODUCTO
# ==============================

@app.route('/admin/actualizar_producto/<int:id>', methods=['POST'])
def actualizar_producto(id):

    if 'usuario' not in session or session['usuario']['rol'] != 'admin':
        return redirect('/login')

    nombre = request.form['nombre']
    precio = request.form['precio']
    stock = request.form['stock']

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE productos 
        SET nombre=%s, precio=%s, stock=%s
        WHERE id=%s
    """,(nombre, precio, stock, id))

    conn.commit()

    return redirect('/admin/productos')

# ==============================
# NUEVO PRODUCTO
# ==============================

@app.route('/admin/nuevo_producto')
def nuevo_producto():

    if 'usuario' not in session or session['usuario']['rol'] != 'admin':
        return redirect('/login')

    return render_template('nuevo_producto.html')

# ==============================
# GUARDAR PRODUCTO
# ==============================

@app.route('/admin/guardar_producto', methods=['POST'])
def guardar_producto():

    if 'usuario' not in session or session['usuario']['rol'] != 'admin':
        return redirect('/login')

    nombre = request.form['nombre']
    precio = request.form['precio']
    stock = request.form['stock']
    imagen = request.form['imagen']

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO productos (nombre, precio, stock, imagen)
        VALUES (%s, %s, %s, %s)
    """,(nombre, precio, stock, imagen))

    conn.commit()

    return redirect('/admin/productos')

# ==============================
# ADMIN PEDIDOS
# ==============================

@app.route('/admin/pedidos')
def admin_pedidos():

    if 'usuario' not in session or session['usuario']['rol'] != 'admin':
        return redirect('/login')

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT p.*, u.nombre 
        FROM pedidos p
        JOIN usuarios u ON p.usuario_id = u.id
        ORDER BY p.fecha DESC
    """)

    pedidos = cursor.fetchall()

    return render_template('admin_pedidos.html', pedidos=pedidos)

# ==============================
# EJECUTAR
# ==============================

if __name__ == '__main__':
    app.run(debug=True)