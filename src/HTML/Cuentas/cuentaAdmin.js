const API = "http://127.0.0.1:8000";
const mensaje = document.getElementById("mensaje");
let categorias = [];

async function pedir(ruta, cuerpo) {
    const respuesta = await fetch(API + ruta, {
        method: cuerpo ? "POST" : "GET",
        headers: {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + sessionStorage.getItem("token")
        },
        body: cuerpo ? JSON.stringify(cuerpo) : undefined
    });

    if (respuesta.status === 401) {
        window.location.href = "inicioSesion.html";
    }

    const datos = await respuesta.json();
    if (!respuesta.ok) {
        throw new Error(typeof datos.detail === "string" ? datos.detail : "Revisa los datos");
    }
    return datos;
}

document.getElementById("gradoAlumnos").addEventListener("change", async (evento) => {
    const grado = evento.target.value
    console.log("Grado elegido:", grado);
    if (!grado) return;

    try{
        const lista = document.getElementById("listaResultados");
        calificaciones = await pedir(`/resultados_grado?id_categoria=${grado}`)
        console.log(calificaciones); 

        lista.replaceChildren(...calificaciones.map(r => {
            const li = document.createElement("li");
            li.textContent = `${r[0]} ${r[1]}: ${r[2]} ${r[3]} puntos`;
            return li;
        }));
    } catch (error) {
        console.error(error);
    }
});

function mostrar(id) {
    mensaje.textContent = "";
    for (const panel of ["resultados"]) {
        document.getElementById(panel).hidden = panel !== id;
    }
}

async function iniciar() {
    try {
        categorias = await pedir("/categorias");
        for (const id of ["gradoAlumnos"]) {
            const select = document.getElementById(id);
            select.add(new Option("Elige el grado", ""));
            for (const c of categorias) select.add(new Option(c.nombre, c.id));
        }
    } catch (error) {
        console.error(error);
        mensaje.textContent = "No se pudo cargar la cuenta.";
    }
}

iniciar();