# -*- coding: utf-8 -*-
"""Modo historia: calcar inscripciones para Mirla y guardar libros para la estantería (paso 6b–6c; datos en escritos.py).
Todo del cliente; se guarda con el mapa de la ranura (st_map['murales'] = {clave: 'c' calcada | 't' traducida} y
st_map['libros'] = [claves]).
"""
import escritos as ES
import sitios as SI
import castillo as CG


class EscritosUI:
    def es_state(self):
        return self.st_map.setdefault('murales', {})

    def es_books(self):
        return self.st_map.setdefault('libros', [])

    def es_read(self, site, mark, title, text):
        """Se acaba de leer algo de un sitio (client_sitios.si_key_e): si es una inscripción, se calca; si es un libro, se guarda."""
        for k, (st, mk, name, _) in ES.MURALES.items():
            if st == site and mk == mark and k not in self.es_state():
                self.es_state()[k] = 'c'
                self.notify(f'Calcas la inscripción en un papel: {name}. Mirla sabrá leerla.', (190, 220, 160))
        for k, (st, mk, name) in ES.LIBROS.items():
            if st == site and mk == mark:
                self.es_take(k, name)

    def es_take(self, k, name):
        if k not in self.es_books():
            self.es_books().append(k)
            self.notify(f'Te llevas «{name}». Lo leerás en la estantería de tu casa.', (230, 210, 160))

    def es_cg_text(self, key):
        """Algo del Castillo Gris que se lee (castillo.LOOK): si es un libro, se guarda."""
        for k, (st, _, name) in ES.LIBROS.items():
            if st == 'cg:' + key:
                self.es_take(k, name)

    def es_mirla(self):
        """Al hablar con Mirla: si llevas inscripciones calcadas, te las traduce (y no abre su menú). True si lo ha hecho."""
        todo = [k for k, v in self.es_state().items() if v == 'c' and k in ES.MURALES]
        if not todo:
            return False
        q = []
        for k in todo:
            self.es_state()[k] = 't'
            q += [('Mirla', ln) for ln in ES.MURALES[k][3]]
        self.es_queue = q[1:]
        self.es_say(*q[0])
        self.sfx.play('ui', 0.5)
        return True

    def es_say(self, who, text):
        self.ca_say(who, text)
        self.vc_dlg['n']['es'] = True             # [E] pasa a la frase siguiente (es_key_e)

    def es_key_e(self):
        d = self.vc_dlg
        if not (self.story and d and d['n'].get('es')):
            return False
        if getattr(self, 'es_queue', None):
            self.es_say(*self.es_queue.pop(0))
        else:
            self.vc_dlg = None
        return True

    def es_update(self, dt):
        """Las traducciones de Mirla, una detrás de otra."""
        if getattr(self, 'es_queue', None) and not self.vc_dlg:
            self.es_say(*self.es_queue.pop(0))

    def es_book_text(self, k):
        st, mk, name = ES.LIBROS[k]
        if st.startswith('cg:'):
            return name, CG.LOOK[st[3:]][1]
        return name, SI.LOOKS[st][mk][1]
