export type Fuente = {
  numero: number;
  documento: string;
  seccion: string;
  puntaje: number;
};

export type Mensaje = {
  id: string;
  rol: "user" | "assistant";
  contenido: string;
  fuentes?: Fuente[];
  error?: string;
  pendiente?: boolean;
};

export type Salud = {
  proveedor: string;
  modelo: string;
  fragmentos: number;
};
