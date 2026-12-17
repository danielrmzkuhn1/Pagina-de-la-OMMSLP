
////////// CARGA LAS PREGUNTAS DESDE UN JSON //////////////////////////////////
async function cargarPreguntas(){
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

////////// ENVIA LAS RESPUESTAS A PYTHON //////////////////////////////////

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