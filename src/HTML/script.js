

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

async function enviarCorreo(){
    try {
        const correo = document.getElementById('correoInput').value;

        const respuesta = await fetch("http://127.0.0.1:8000/enviar-correo", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({correo: correo})
        });

        const codigo = await respuesta.json();

        console.log(codigo);

    } catch (error) {
        console.error("Error:", error);
    }
}

async function enviarCodigo(){
    let respuesta="";
    try {
        const codigo = document.getElementById('codigo').value;

        const peticion = await fetch("http://127.0.0.1:8000/verificar-codigo", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({codigo: codigo, correo: document.getElementById('correoInput').value})
        });

        respuesta = await peticion.json();
    } catch (error) {
        console.error("Error:", error);
    }

    if(respuesta == "codigo correcto"){
        window.location.href = "inicio.html"
    }
    
    console.log(respuesta);
    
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