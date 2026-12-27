const mensaje = document.getElementById("mensaje");

////////// VALIDA EL CODIGO EN PYTHON Y PASA AL EXAMEN //////////////////////////////////

async function entrar() {
    const codigo = document.getElementById("codigo").value.trim();
    const nombre = document.getElementById("nombre").value.trim();
    const apellidos = document.getElementById("apellidos").value.trim();
    const genero = document.getElementById("genero").value.trim();

    if (!codigo || !nombre || !apellidos || !genero) {
        mensaje.textContent = "Llena el código, tu nombre, tus apellidos y tu genero.";
        return;
    }

    try {
        const respuesta = await fetch("http://127.0.0.1:8000/examen/iniciar", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ codigo, nombre, apellidos, genero})
        });

        const datos = await respuesta.json();

        if (!respuesta.ok) {
            mensaje.textContent = typeof datos.detail === "string" ? datos.detail : "Revisa los datos";
            return;
        }

        sessionStorage.setItem("tokenExamen", datos.token);
        window.location.href = "forms.html";

    } catch (error) {
        console.error(error);
        mensaje.textContent = "No se pudo conectar con el servidor.";
    }
}
