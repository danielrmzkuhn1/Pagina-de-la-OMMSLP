const API = "http://127.0.0.1:8000";
const mensaje = document.getElementById("mensaje");
let categorias = [];

////////// PETICIONES CON EL TOKEN DE LA SESION //////////////////////////////////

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

function mostrar(id) {
    mensaje.textContent = "";
    for (const panel of ["panelHorarios", "panelAlumnos", "panelPrueba"]) {
        document.getElementById(panel).hidden = panel !== id;
    }
    for (const boton of document.querySelectorAll(".barra-acciones button")) {
        boton.classList.toggle("activa", boton.getAttribute("onclick").includes(id));
    }
}

function cerrarSesion() {
    sessionStorage.removeItem("token");
    window.location.replace("../Info/inicio.html");
}

////////// HORARIOS //////////////////////////////////

async function cargarHorarios() {
    const lista = document.getElementById("listaHorarios");
    const horarios = await pedir("/mis-horarios");

    const hoy = new Date();
    hoy.setHours(0, 0, 0, 0);    
    const vigentes = horarios.filter(h => new Date(h.fecha_hora) >= hoy);

    lista.replaceChildren(...vigentes.map(h => {
        const li = document.createElement("li");
        li.textContent = `${new Date(h.fecha_hora).toLocaleString("es-MX")}. Clave de acceso: ${h.clave}`;
        return li;
    }));

    if (vigentes.length === 0) {
        const li = document.createElement("li");
        li.textContent = "No hay exámenes programados.";
        lista.appendChild(li);
    }
}

async function agendarHorario() {
    const valor = document.getElementById("fechaHora").value;
    const grado = document.getElementById("gradoHorario").value;
    if (!grado || !valor) {
        mensaje.textContent = "Elige el grado, la fecha y la hora.";
        return;
    }

    try {
        const datos = await pedir("/agendar-horario", { id_categoria: Number(grado), fecha_hora: new Date(valor).toISOString() });
        mensaje.textContent = "Examen agendado. Clave de acceso: " + datos.clave;
        await cargarHorarios();
    } catch (error) {
        mensaje.textContent = error.message;
    }
}

////////// ALUMNOS //////////////////////////////////

function crearSelect(nombre, opciones, texto) {
    const select = document.createElement("select");
    select.name = nombre;
    select.required = true;
    select.add(new Option(texto, ""));
    for (const [valor, etiqueta] of opciones) select.add(new Option(etiqueta, valor));
    return select;
}

function agregarFila() {
    const fila = document.createElement("div");
    fila.className = "fila-alumno";

    for (const [nombre, texto, maximo] of [["nombre", "Nombre", 120], ["apellidos", "Apellidos", 180]]) {
        const input = document.createElement("input");
        Object.assign(input, { name: nombre, placeholder: texto, required: true, maxLength: maximo });
        fila.appendChild(input);
    }

    fila.appendChild(crearSelect("genero", [
        ["FEMENINO", "Femenino"], ["MASCULINO", "Masculino"],
        ["OTRO", "Otro"], ["NO_ESPECIFICADO", "Prefiero no decir"]
    ], "Género"));

    const puntaje = document.createElement("input");
    Object.assign(puntaje, { name: "puntaje", type: "number", placeholder: "Puntaje", required: true, min: 0, step: 1 });
    fila.appendChild(puntaje);

    const quitar = document.createElement("button");
    quitar.type = "button";
    quitar.textContent = "Quitar";
    quitar.onclick = () => {
        if (document.querySelectorAll(".fila-alumno").length > 1) fila.remove();
    };
    fila.appendChild(quitar);

    document.getElementById("filas").appendChild(fila);
}

document.getElementById("formAlumnos").addEventListener("submit", async (evento) => {
    evento.preventDefault();

    const alumnos = [...document.querySelectorAll(".fila-alumno")].map(fila => {
        const valor = nombre => fila.querySelector(`[name="${nombre}"]`).value;
        return {
            nombre: valor("nombre"),
            apellidos: valor("apellidos"),
            genero: valor("genero"),
            puntaje: Number(valor("puntaje")),
        };
    });

    try {
        const datos = await pedir("/registrar-alumnos", {
            id_categoria: Number(document.getElementById("gradoAlumnos").value),
            alumnos
        });
        mensaje.textContent = `Alumnos registrados: ${datos.registrados}`;
        document.getElementById("filas").replaceChildren();
        agregarFila();
    } catch (error) {
        mensaje.textContent = error.message;
    }
});

////////// AL ABRIR LA PAGINA //////////////////////////////////

async function iniciar() {
    try {
        const escuela = await pedir("/mi-cuenta");
        document.getElementById("nombreEscuela").textContent = escuela.nombre;
        categorias = await pedir("/categorias");
        for (const id of ["gradoHorario", "gradoAlumnos"]) {
            const select = document.getElementById(id);
            select.add(new Option("Elige el grado", ""));
            for (const c of categorias) select.add(new Option(c.nombre, c.id));
        }
        agregarFila();
        await cargarHorarios();
    } catch (error) {
        console.error(error);
        mensaje.textContent = "No se pudo cargar la cuenta.";
    }
}

iniciar();
