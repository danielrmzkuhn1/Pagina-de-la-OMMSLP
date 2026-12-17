

async function cargarPreguntas() {
    try {
        const respuesta = await fetch("preguntas.json");

        if (!respuesta.ok) {
            throw new Error("No se pudo encontrar preguntas.json");
        }

        const datos = await respuesta.json();

        const resultado = document.getElementById("resultado");
        resultado.innerHTML = "";

        datos.preguntas.forEach((pregunta, i) => {
            const contenedor = document.createElement("div");
            contenedor.className = "pregunta";

            const label = document.createElement("label");
            label.textContent = pregunta;

            const input = document.createElement("input");
            input.type = "text";
            input.inputMode = "numeric";
            input.maxLength = 3;
            input.pattern = "[0-9]{1,3}";

            input.addEventListener("input", function () {
                this.value = this.value.replace(/[^0-9]/g, '').slice(0, 3);
            });

            contenedor.appendChild(label);
            contenedor.appendChild(input);

            resultado.appendChild(contenedor);
        });

    } catch (error) {
        console.error(error);
        document.getElementById("resultado").textContent = error.message;
    }

}

async function enviarRespuestas() {

    const respuestas = [];
    const i = 1;

    document.querySelectorAll(".pregunta").forEach(contenedor => {

        const respuesta = contenedor.querySelector("input").value;

        respuestas.push(respuesta === "" ? null : Number(respuesta));

    });
    
    const respuesta = await fetch("http://127.0.0.1:8000/guardar-respuestas", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify(respuestas)
    });

    const datos = await respuesta.json();

    console.log(datos);

}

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

            // console.log("Correo:", correo);
            // console.log("Teléfono:", telefono);
            // console.log("Escuela:", JSON.parse(sessionStorage.getItem("escuela")));
            window.location.href = "inicioSesion.html";
        } else {
            mensaje.textContent = "Código incorrecto.";
        }
    } catch (error) {
        console.error(error);
        mensaje.textContent = "No se pudo verificar el código.";
    }
}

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

        const resp = await respuesta.json();
        console.log(resp);

        if(resp == "Correo innexistente"){
            mensaje.textContent = "No existe una cuenta con ese correo. ¿Quieres crear una cuenta?";
            const boton = document.createElement("button");
            boton.textContent = "Crear cuenta";
            boton.onclick = () => window.location.href = "crearCuenta.html";
            mensaje.appendChild(boton);
        }
        else if(resp == "Contraseña incorrecta"){
            mensaje.textContent = "Las contraseñas no coinciden";
        }
        else if(resp == "Contraseña correcta"){
            window.location.href = "cuenta.html";
        }
    }
    catch (error) {
        console.error(error);
        mensaje.textContent = "No se pudo iniciar sesion";
    }
}
