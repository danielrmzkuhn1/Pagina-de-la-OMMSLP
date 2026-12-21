const API = "http://127.0.0.1:8000";
const token = sessionStorage.getItem("tokenExamen");

// Sin código no se puede ver el examen
if (!token) {
    window.location.href = "codigo.html";
}

const mensaje = document.getElementById("mensaje");

async function pedir(ruta, cuerpo) {
    const respuesta = await fetch(API + ruta, {
        method: cuerpo ? "POST" : "GET",
        headers: {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token
        },
        body: cuerpo ? JSON.stringify(cuerpo) : undefined
    });

    if (respuesta.status === 401) {
        sessionStorage.removeItem("tokenExamen");
        window.location.href = "codigo.html";
    }

    const datos = await respuesta.json();
    if (!respuesta.ok) {
        throw new Error(typeof datos.detail === "string" ? datos.detail : "Revisa los datos");
    }
    return datos;
}


////////// CARGA LAS PREGUNTAS DESDE PYTHON //////////////////////////////////
async function cargarPreguntas(){
    try {
        const datos = await pedir("/examen/preguntas");

        document.getElementById("titulo").textContent = datos.titulo;

        const resultado = document.getElementById("resultado");
        resultado.innerHTML = "";

        datos.preguntas.forEach(pregunta => {
            const contenedor = document.createElement("div");
            contenedor.className = "pregunta";
            contenedor.dataset.id = pregunta.id;

            const label = document.createElement("label");
            label.textContent = pregunta.enunciado;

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

        document.getElementById("botonEnviar").hidden = false;

    } catch (error) {
        console.error(error);
        document.getElementById("titulo").textContent = "Examen";
        mensaje.textContent = error.message;
    }
}

////////// ENVIA LAS RESPUESTAS A PYTHON //////////////////////////////////

async function enviarRespuestas() {

    const respuestas = [...document.querySelectorAll(".pregunta")].map(contenedor => ({
        id_problema: Number(contenedor.dataset.id),
        valor: contenedor.querySelector("input").value || null
    }));

    try {
        await pedir("/examen/enviar", { respuestas });

        sessionStorage.removeItem("tokenExamen");
        document.getElementById("resultado").innerHTML = "";
        document.getElementById("botonEnviar").hidden = true;
        document.getElementById("titulo").textContent = "Examen enviado";
        mensaje.textContent = "Tus respuestas se guardaron. Ya puedes cerrar esta página.";

    } catch (error) {
        mensaje.textContent = error.message;
    }

}

cargarPreguntas();
