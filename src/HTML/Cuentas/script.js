////////// ENVIA UN CORREO CON UN CODIGO DE VERIFICACION //////////////////////////////////

async function enviarCorreo() {
    const mensaje = document.getElementById("mensaje");
    mensaje.textContent = "Enviando código...";

    try {
        const respuesta = await fetch("http://127.0.0.1:8000/enviar-correo", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ correo: document.getElementById("correoInput").value })
        });
        if (!respuesta.ok) throw new Error(respuesta.status);

        document.getElementById("pasoCodigo").hidden = false;
        mensaje.textContent = "Revisa tu correo.";
    } catch (error) {
        console.error(error);
        mensaje.textContent = "Ya se ha enviado un codigo a este correo";
    }
}

////////// ENVIA EL CODIGO INGRESADO A PYTHON //////////////////////////////////

async function enviarCodigo() {
    const mensaje = document.getElementById("mensaje");
    const correo = document.getElementById("correoInput").value;
    const telefono = document.getElementById("telefono").value.trim();
    const codigo = document.getElementById("codigo").value.trim();
    const password = document.getElementById("password").value;
    const cct = JSON.parse(sessionStorage.getItem("escuela")).cct;
    console.log(cct);

    try {
        const respuesta = await fetch("http://127.0.0.1:8000/verificar-codigo", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ codigo: codigo, correo: correo })
        });

        if (await respuesta.json() === "codigo correcto") {
            mensaje.textContent = "Código correcto.";

            const respuesta = await fetch("http://127.0.0.1:8000/guardar-cuenta", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({correo: correo, telefono: telefono, contrasena: password, cct: cct})
            });

            if (!respuesta.ok) throw new Error(respuesta.status);

            window.location.href = "inicioSesion.html";
        } else {
            mensaje.textContent = "Código incorrecto.";
        }
    } catch (error) {
        console.error(error);
        mensaje.textContent = "No se pudo verificar el código.";
    }
}

////////// BUSCA LOS DATOS DE UNA ESCUELA EN UNA BD //////////////////////////////////

async function encontrarEscuela(){
    try {
        const cct = document.getElementById('cct').value;

        const peticion = await fetch("http://127.0.0.1:8000/encontrar-escuela", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({cct: cct})
        });

        respuesta = await peticion.json();
        //console.log(respuesta)

        document.getElementById("nombre").textContent = respuesta["nombre"];
        document.getElementById("municipio").textContent = respuesta["municipio"];
        document.getElementById("nivel").textContent = respuesta["nivel"];

        // // Mostrar el contenedor
        document.getElementById("resultado").hidden = false;
    } catch (error) {
        console.error("Error:", error);
    }
}

////////// GUARDA LOS DATOS DE LA ESCUELA PARA PASARLOS A LA SIGUIENTE PAGINA //////////////////////////////////

function siguiente() {
    const escuela = {
        cct: document.getElementById("cct").value,
        nombre: document.getElementById("nombre").textContent,
        municipio: document.getElementById("municipio").textContent,
        nivel: document.getElementById("nivel").textContent
    };

    sessionStorage.setItem("escuela", JSON.stringify(escuela));
    window.location.href = "contacto.html";
}

////////// VALIDA QUE LOS DATOS INGRESADOS PARA CREAR CUENTA SEAN VALIDOS //////////////////////////////////

function validarDatos() {
    const correo = document.getElementById("correoInput");
    const telefono = document.getElementById("telefono").value.trim();
    const password = document.getElementById("password").value;
    const confirmacion = document.getElementById("confirmacion").value;
    const mensaje = document.getElementById("mensaje");

    if (!correo.value || !correo.checkValidity()) {
        mensaje.textContent = "Escribe un correo válido.";
    } else if (!/^\d{10}$/.test(telefono)) {
        mensaje.textContent = "El teléfono debe tener 10 dígitos.";
    } else if (password.length < 8) {
        mensaje.textContent = "La contraseña debe tener al menos 8 caracteres.";
    } else if (password !== confirmacion) {
        mensaje.textContent = "Las contraseñas no coinciden.";
    } else {
        enviarCorreo();
    }
}

////////// INTENTA INICIAR SESION CON EL CORREO DADO //////////////////////////////////

async function iniciarSesion(){
    const correo = document.getElementById("correoInput").value;
    const contrasena = document.getElementById("contraseña").value.trim();
    const mensaje = document.getElementById("mensaje");

    try {
        const respuesta = await fetch("http://127.0.0.1:8000/iniciar-sesion", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ correo: correo, contrasena: contrasena})
        });

        const datos = await respuesta.json();
        const resp = datos.resultado;

        if(resp["resultado"] == "Correo innexistente"){
            mensaje.textContent = "No existe una cuenta con ese correo. ¿Quieres crear una cuenta?";
            const boton = document.createElement("button");
            boton.textContent = "Crear cuenta";
            boton.onclick = () => window.location.href = "crearCuenta.html";
            mensaje.appendChild(boton);
        }
        else if(resp["resultado"] == "Contraseña incorrecta"){
            mensaje.textContent = "Las contraseñas no coinciden";
        }
        else if(resp["resultado"] == "Contraseña correcta"){

            const paginas = {
                "Escuela": "cuenta.html",
                "Administrador": "cuentaAdmin.html"
            };

            if (paginas[resp["tipo"]]) {
                window.location.href = paginas[resp["tipo"]];
            } else {
                mensaje.textContent = "Tipo de cuenta no reconocido";
            }

            buscarTipoCuenta();
        }
    }
    catch (error) {
        console.error(error);
        mensaje.textContent = "No se pudo iniciar sesion";
    }
}
