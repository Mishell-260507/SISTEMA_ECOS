from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .forms import AlertaForm
from django.db.models import Q
from .models import Alerta
from comunidades.models import Comunidad
from django.contrib.auth.decorators import login_required
from usuarios.decorators import gestor_requerido
import csv
import io
from datetime import datetime, date
from decimal import Decimal, InvalidOperation

import openpyxl
from django.http import HttpResponse


@login_required
@gestor_requerido
def registrar_alerta(request):

    if request.method == 'POST':
        formulario = AlertaForm(request.POST, request.FILES)

        if formulario.is_valid():
            formulario.save()

            messages.success(
                request,
                '¡La alerta se registró correctamente!'
            )

            return redirect('registrar_alerta')

        else:
            messages.error(
                request,
                'No se pudo registrar la alerta. Revisa los campos.'
            )

    else:
        formulario = AlertaForm()

    return render(
        request,
        'alertas/registrar_alerta.html',
        {'formulario': formulario}
    )


@login_required
def listar_alertas(request):
    
    alertas = Alerta.objects.select_related(
        'comunidad_relacionada'
    ).all().order_by('-fecha_creacion')

    busqueda = request.GET.get('buscar', '')
    comunidad_id = request.GET.get('comunidad', '')
    comunidad_seleccionada = int(comunidad_id) if comunidad_id.isdigit() else None
    estado = request.GET.get('estado', '')
    tipo = request.GET.get('tipo', '')
    fecha_desde = request.GET.get('fecha_desde', '')
    fecha_hasta = request.GET.get('fecha_hasta', '')

    if busqueda:
        alertas = alertas.filter(
            Q(codigo__icontains=busqueda) |
            Q(descripcion__icontains=busqueda) |
            Q(comunidad_relacionada__nombre__icontains=busqueda)
        )

    if comunidad_id:
        alertas = alertas.filter(
            comunidad_relacionada_id=comunidad_id
        )

    if estado:
        alertas = alertas.filter(estado=estado)

    if tipo:
        alertas = alertas.filter(tipo=tipo)

    if fecha_desde:
        alertas = alertas.filter(fecha_reporte__gte=fecha_desde)

    if fecha_hasta:
        alertas = alertas.filter(fecha_reporte__lte=fecha_hasta)

    comunidades = Comunidad.objects.filter(
        activa=True
    ).order_by('nombre')

    return render(
        request,
        'alertas/listar_alertas.html',
        {
            'alertas': alertas,
            'busqueda': busqueda,
            'comunidades': comunidades,
            'comunidad_seleccionada': comunidad_seleccionada,
            'estado_seleccionado': estado,
            'tipo_seleccionado': tipo,
            'tipos': Alerta.TIPOS_ALERTA,
            'fecha_desde': fecha_desde,
            'fecha_hasta': fecha_hasta,
            'estados': Alerta.ESTADOS,
        }
    )


@login_required
@gestor_requerido
def editar_alerta(request, id):
    alerta = get_object_or_404(Alerta, id=id)

    if request.method == 'POST':
        formulario = AlertaForm(request.POST, request.FILES, instance=alerta)
        if formulario.is_valid():
            formulario.save()
            messages.success(request, 'La alerta se actualizó correctamente.')
            return redirect('listar_alertas')
        messages.error(request, 'No se pudo actualizar la alerta.')
    else:
        formulario = AlertaForm(instance=alerta)

    return render(request, 'alertas/registrar_alerta.html', {
        'formulario': formulario,
        'editando': True,
    })


@login_required
@gestor_requerido
def eliminar_alerta(request, id):
    alerta = get_object_or_404(Alerta, id=id)

    if request.method == 'POST':
        alerta.delete()
        messages.success(request, 'La alerta fue eliminada correctamente.')

    return redirect('listar_alertas')


@login_required
@gestor_requerido
def importar_alertas(request):
    importados = 0
    duplicados = 0
    errores = []

    if request.method == 'POST':
        archivo = request.FILES.get('archivo')

        if not archivo:
            messages.error(request, 'Selecciona un archivo CSV o Excel.')
            return render(request, 'alertas/importar_alertas.html')

        nombre = archivo.name.lower()

        try:
            filas = []

            if nombre.endswith('.csv'):
                texto = archivo.read().decode('utf-8-sig')
                lector = csv.DictReader(io.StringIO(texto))
                filas = list(lector)
            elif nombre.endswith('.xlsx'):
                libro = openpyxl.load_workbook(archivo, read_only=True, data_only=True)
                hoja = libro.active
                filas_excel = list(hoja.iter_rows(values_only=True))

                if not filas_excel:
                    raise ValueError('El archivo Excel está vacío.')

                encabezados = [
                    str(valor).strip().lower().replace(' ', '_').replace('.', '_') if valor else ''
                    for valor in filas_excel[0]
                ]
                filas = [
                    dict(zip(encabezados, fila))
                    for fila in filas_excel[1:] if any(valor is not None for valor in fila)
                ]
            else:
                raise ValueError('Formato no permitido. Usa CSV o XLSX.')

            for numero, fila in enumerate(filas, start=2):
                try:
                    datos = {
                        str(clave).strip().lower().replace(' ', '_').replace('.', '_'): valor
                        for clave, valor in fila.items() if clave
                    }

                    def valor(*nombres, defecto=''):
                        for nombre_campo in nombres:
                            clave = nombre_campo.lower().replace(' ', '_')
                            contenido = datos.get(clave)
                            if contenido not in (None, ''):
                                return str(contenido).strip()
                        return defecto

                    codigo = valor('codigo', 'code', '_id', defecto='')
                    if not codigo:
                        codigo = f'IMP-{numero:05d}'

                    tipo_texto = valor('tipo', 'tipo_alerta', 'tipo_de_alerta').lower()
                    tipos_alias = {
                        'minería ilegal': 'mineria', 'mineria ilegal': 'mineria', 'mineria': 'mineria',
                        'tala ilegal': 'tala', 'tala': 'tala',
                        'contaminación de agua': 'contaminacion', 'contaminacion de agua': 'contaminacion', 'contaminacion': 'contaminacion',
                        'invasión territorial': 'invasion', 'invasion territorial': 'invasion', 'invasion': 'invasion',
                        'otro': 'otro', '': 'otro',
                    }
                    tipo = tipos_alias.get(tipo_texto, 'otro')

                    fecha_texto = datos.get('fecha_reporte')
                    if fecha_texto in (None, ''):
                        fecha_texto = datos.get('fecha') or datos.get('_submission_time')

                    if isinstance(fecha_texto, (datetime, date)):
                        fecha_reporte = fecha_texto.date() if isinstance(fecha_texto, datetime) else fecha_texto
                    else:
                        texto_fecha = str(fecha_texto).strip() if fecha_texto else ''
                        fecha_reporte = date.today()
                        for formato in ('%Y-%m-%d', '%d/%m/%Y', '%Y/%m/%d', '%d-%m-%Y', '%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M:%S.%f'):
                            try:
                                fecha_reporte = datetime.strptime(texto_fecha[:19] if 'T' in texto_fecha else texto_fecha, formato).date()
                                break
                            except ValueError:
                                continue

                    descripcion = valor('descripcion', 'descripción', 'observaciones', 'detalle', defecto='Sin descripción registrada.')

                    comunidad = None
                    comunidad_nombre = valor('comunidad', 'community', 'comunidad_nombre', 'nombre_comunidad')
                    comunidad_id = valor('comunidad_id', 'comunidad_relacionada_id')

                    if comunidad_id:
                        try:
                            comunidad = Comunidad.objects.filter(id=int(comunidad_id)).first()
                        except (ValueError, TypeError):
                            comunidad = None
                    if not comunidad and comunidad_nombre:
                        comunidad = Comunidad.objects.filter(nombre__iexact=comunidad_nombre).first()

                    if Alerta.objects.filter(codigo=codigo).exists():
                        duplicados += 1
                        continue

                    estado_texto = valor('estado', defecto='pendiente').lower()
                    estados_alias = {
                        'pendiente': 'pendiente', 'en revisión': 'revision', 'revision': 'revision',
                        'en revision': 'revision', 'verificada': 'verificada', 'atendida': 'atendida',
                        'descartada': 'descartada', '': 'pendiente'
                    }
                    estado = estados_alias.get(estado_texto, 'pendiente')

                    fuente_texto = valor('fuente', defecto='manual').lower()
                    fuente = 'kobo' if 'kobo' in fuente_texto else 'manual'

                    def decimal_opcional(*nombres_campo):
                        for nombre_campo in nombres_campo:
                            contenido = datos.get(nombre_campo)
                            if contenido not in (None, ''):
                                try:
                                    return Decimal(str(contenido).replace(',', '.'))
                                except InvalidOperation:
                                    return None
                        return None

                    latitud = decimal_opcional('latitud', '_latitud', 'latitude', 'y')
                    longitud = decimal_opcional('longitud', '_longitud', 'longitude', 'x')

                    if latitud is None or longitud is None:
                        geolocalizacion = datos.get('_geolocation') or datos.get('geolocation') or datos.get('ubicacion')
                        if geolocalizacion:
                            import re
                            coordenadas = re.findall(r'-?\d+(?:\.\d+)?', str(geolocalizacion))
                            if len(coordenadas) >= 2:
                                try:
                                    latitud = latitud or Decimal(coordenadas[0])
                                    longitud = longitud or Decimal(coordenadas[1])
                                except InvalidOperation:
                                    pass

                    campos_conocidos = {
                        'codigo','code','_id','tipo','tipo_alerta','tipo_de_alerta','fecha_reporte','fecha','_submission_time',
                        'descripcion','descripción','observaciones','detalle','comunidad','community','comunidad_nombre','nombre_comunidad',
                        'comunidad_id','comunidad_relacionada_id','estado','fuente','latitud','_latitud','latitude','y','longitud','_longitud','longitude','x','id_externo'
                    }
                    datos_adicionales = {}
                    for clave, contenido in datos.items():
                        if clave not in campos_conocidos and contenido not in (None, ''):
                            datos_adicionales[clave] = str(contenido)

                    def entero_opcional(*nombres_campo):
                        for nombre_campo in nombres_campo:
                            contenido = datos.get(nombre_campo)
                            if contenido not in (None, ''):
                                try:
                                    return int(str(contenido).split('.')[0])
                                except (ValueError, TypeError):
                                    return None
                        return None

                    def booleano(valor_texto):
                        return str(valor_texto).strip().lower() in ('si','sí','true','1','yes','s')

                    Alerta.objects.create(
                        codigo=codigo,
                        tipo=tipo,
                        fecha_reporte=fecha_reporte,
                        comunidad=comunidad.nombre if comunidad else (comunidad_nombre or 'Otra comunidad'),
                        comunidad_relacionada=comunidad,
                        descripcion=descripcion,
                        latitud=latitud,
                        longitud=longitud,
                        estado=estado,
                        fuente=fuente,
                        id_externo=valor('id_externo', '_id') or None,
                        territorio=valor('territorio', 'sector', 'lugar_referencia'),
                        provincia=valor('provincia'),
                        distrito=valor('distrito'),
                        referencia=valor('referencia', 'lugar_referencia'),
                        nombre_reportante=valor('nombre_reportante', 'reportante'),
                        numero_contacto=valor('numero_contacto', 'telefono'),
                        autoriza_identificacion=booleano(valor('autoriza_identificacion', 'identificacion_autorizada')), 
                        lengua=valor('lengua', 'idioma'),
                        consentimiento=booleano(valor('consentimiento')),
                        personas_afectadas=entero_opcional('personas_afectadas'),
                        familias_afectadas=entero_opcional('familias_afectadas'),
                        grupos_afectados=[p.strip() for p in valor('grupos_afectados', 'grupo_afectado').split(',') if p.strip()],
                        riesgo_para_comunidad=valor('riesgo_para_comunidad', 'nivel_riesgo', defecto='bajo').lower(),
                        recursos_afectados=valor('recursos_afectados'),
                        hay_riesgo_sanitario=booleano(valor('hay_riesgo_sanitario', 'riesgo_sanitario')),
                        danos_detectados=valor('danos_detectados', 'daños_detectados'),
                        acciones_tomadas=valor('acciones_tomadas'),
                        autoridad_consultada=valor('autoridad_consultada'),
                        requiere_apoyo=booleano(valor('requiere_apoyo')),
                        tipo_apoyo=valor('tipo_apoyo'),
                        evidencia_documental=valor('evidencia_documental', 'documento', 'expediente'),
                        observaciones_comunitarias=valor('observaciones_comunitarias', 'observaciones'),
                        datos_adicionales=datos_adicionales,
                    )
                    importados += 1
                except (ValueError, InvalidOperation, TypeError, AttributeError) as error:
                    errores.append(f'Fila {numero}: {error}')

            if importados:
                messages.success(request, f'Se importaron {importados} alerta(s).')
            if duplicados:
                messages.warning(request, f'Se omitieron {duplicados} código(s) duplicado(s).')
            if errores:
                messages.error(request, 'Se omitieron filas con errores: ' + ' '.join(errores[:5]))

        except (UnicodeDecodeError, ValueError, csv.Error, openpyxl.utils.exceptions.InvalidFileException) as error:
            messages.error(request, f'Error al procesar el archivo: {error}')

    return render(request, 'alertas/importar_alertas.html')


def alertas_filtradas(request):
    alertas = Alerta.objects.select_related('comunidad_relacionada').all().order_by('-fecha_creacion')

    busqueda = request.GET.get('buscar', '')
    comunidad_id = request.GET.get('comunidad', '')
    estado = request.GET.get('estado', '')
    tipo = request.GET.get('tipo', '')
    fecha_desde = request.GET.get('fecha_desde', '')
    fecha_hasta = request.GET.get('fecha_hasta', '')

    if busqueda:
        alertas = alertas.filter(
            Q(codigo__icontains=busqueda) |
            Q(descripcion__icontains=busqueda) |
            Q(comunidad_relacionada__nombre__icontains=busqueda)
        )
    if comunidad_id:
        alertas = alertas.filter(comunidad_relacionada_id=comunidad_id)
    if estado:
        alertas = alertas.filter(estado=estado)
    if tipo:
        alertas = alertas.filter(tipo=tipo)
    if fecha_desde:
        alertas = alertas.filter(fecha_reporte__gte=fecha_desde)
    if fecha_hasta:
        alertas = alertas.filter(fecha_reporte__lte=fecha_hasta)

    return alertas


@login_required
@gestor_requerido
def exportar_alertas(request, formato):
    alertas = alertas_filtradas(request)
    encabezados = [
        'codigo', 'tipo', 'fecha_reporte', 'comunidad', 'descripcion',
        'latitud', 'longitud', 'estado', 'fuente', 'id_externo', 'datos_adicionales'
    ]

    filas = []
    for alerta in alertas:
        filas.append([
            alerta.codigo,
            alerta.tipo,
            alerta.fecha_reporte.strftime('%Y-%m-%d'),
            alerta.comunidad_relacionada.nombre if alerta.comunidad_relacionada else alerta.comunidad,
            alerta.descripcion,
            str(alerta.latitud) if alerta.latitud is not None else '',
            str(alerta.longitud) if alerta.longitud is not None else '',
            alerta.estado,
            alerta.fuente,
            alerta.id_externo or '',
            '; '.join(f'{clave}: {valor}' for clave, valor in alerta.datos_adicionales.items()),
        ])

    if formato == 'xlsx':
        libro = openpyxl.Workbook()
        hoja = libro.active
        hoja.title = 'Alertas'
        hoja.append(encabezados)
        for fila in filas:
            hoja.append(fila)

        for columna in hoja.columns:
            longitud = max(len(str(celda.value or '')) for celda in columna)
            hoja.column_dimensions[columna[0].column_letter].width = min(max(longitud + 2, 12), 50)

        salida = io.BytesIO()
        libro.save(salida)
        respuesta = HttpResponse(
            salida.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        respuesta['Content-Disposition'] = 'attachment; filename="alertas_ecos.xlsx"'
        return respuesta

    respuesta = HttpResponse(content_type='text/csv; charset=utf-8')
    respuesta['Content-Disposition'] = 'attachment; filename="alertas_ecos.csv"'
    respuesta.write('\ufeff')
    escritor = csv.writer(respuesta)
    escritor.writerow(encabezados)
    escritor.writerows(filas)
    return respuesta


@login_required
@gestor_requerido
def descargar_plantilla_kobo(request):
    libro = openpyxl.Workbook()

    survey = libro.active
    survey.title = 'survey'
    survey.append(['type', 'name', 'label::Spanish', 'hint::Spanish', 'required', 'constraint', 'constraint_message::Spanish', 'relevant', 'appearance', 'choice_filter', 'calculation', 'parameters'])

    filas_survey = [
        ['start', 'inicio_registro', 'Inicio del registro', '', 'no', '', '', '', '', '', '', ''],
        ['today', 'fecha_reporte', 'Fecha del reporte', 'Fecha en que se registra la situación', 'yes', '', '', '', '', '', '', ''],
        ['text', 'codigo', 'Código de la alerta', 'Si no conoce el código, deje el campo vacío', 'no', '', '', '', '', '', '', ''],
        ['begin_group', 'grupo_registrante', 'Datos del reportante', '', 'no', '', '', '', 'field-list', '', '', ''],
        ['text', 'nombre_reportante', 'Nombre del reportante', 'Opcional. Puede usar iniciales o un seudónimo', 'no', '', '', '', '', '', '', ''],
        ['select_one si_no', 'autoriza_identificacion', '¿Autoriza compartir su identificación?', 'La participación es voluntaria', 'yes', '', '', '', '', '', '', ''],
        ['text', 'numero_contacto', 'Número de contacto', 'No compartirlo públicamente', 'no', 'regex(., \'^$|^[+]?[0-9() -]{7,20}$\')', 'Ingrese un número válido o deje el campo vacío', '${autoriza_identificacion}=\'si\'', '', '', '', ''],
        ['select_one lengua', 'lengua', 'Lengua preferida', '', 'no', '', '', '', '', '', '', ''],
        ['select_one si_no', 'consentimiento', '¿Consiente registrar esta información?', 'Debo explicar el uso comunitario antes de continuar', 'yes', '', '', '${autoriza_identificacion}!=\'\'', '', '', '', ''],
        ['end_group', '', '', '', '', '', '', '', '', '', '', ''],

        ['begin_group', 'grupo_ubicacion', 'Ubicación territorial', '', 'no', '', '', '', 'field-list', '', '', ''],
        ['geopoint', '_geolocation', 'Ubicación exacta del incidente', 'Active el GPS al llegar al lugar', 'no', '', '', '', 'placement-map', '', '', ''],
        ['select_one comunidad', 'comunidad', 'Comunidad', 'Seleccione la comunidad afectada', 'yes', '', '', '', '', '', '', ''],
        ['text', 'territorio', 'Nombre del territorio o sector', 'Zona, río, parcela, quebrada o centro poblado', 'no', '', '', '', '', '', '', ''],
        ['text', 'provincia', 'Provincia', '', 'no', '', '', '', '', '', '', ''],
        ['text', 'distrito', 'Distrito', '', 'no', '', '', '', '', '', '', ''],
        ['text', 'lugar_referencia', 'Referencia adicional', 'Punto visible o lugar cercano', 'no', '', '', '', '', '', '', ''],
        ['end_group', '', '', '', '', '', '', '', '', '', '', ''],

        ['begin_group', 'grupo_alerta', 'Información de la alerta', '', 'no', '', '', '', 'field-list', '', '', ''],
        ['select_one tipo_alerta', 'tipo', 'Tipo de alerta', '', 'yes', '', '', '', '', '', '', ''],
        ['select_one estado_alerta', 'estado', 'Estado inicial', '', 'yes', '', '', '', '', '', '', ''],
        ['select_one fuente_alerta', 'fuente', 'Fuente de la información', '', 'yes', '', '', '', '', '', '', ''],
        ['text', 'codigo_fuente', 'Código externo o de referencia', 'Ejemplo: Kobo, expediente o ficha', 'no', '', '', '', '', '', '', ''],
        ['text', 'descripcion', 'Descripción detallada', 'Explique qué ocurrió, cuándo comenzó y qué evidencia existe', 'yes', 'string-length(.) >= 20', 'La descripción debe tener al menos 20 caracteres', '', 'multiline', '', '', ''],
        ['select_one momento', 'momento_ocurrencia', '¿Cuándo ocurrió?', '', 'no', '', '', '', '', '', '', ''],
        ['date', 'fecha_ocurrencia', 'Fecha aproximada del incidente', '', 'no', '. <= today()', 'La fecha no puede ser posterior a hoy', '${momento_ocurrencia}=\'histórico\' or ${momento_ocurrencia}=\'en_curso\'', '', '', '', ''],
        ['select_one frecuencia', 'frecuencia', 'Frecuencia o recurrencia', '', 'no', '', '', '', '', '', '', ''],
        ['end_group', '', '', '', '', '', '', '', '', '', '', ''],

        ['begin_group', 'grupo_impacto', 'Impacto territorial y humano', '', 'no', '', '', '', 'field-list', '', '', ''],
        ['integer', 'personas_afectadas', 'Número aproximado de personas afectadas', 'Use 0 si no hubo personas afectadas', 'no', '. >= 0 and . <= 1000000', 'Ingrese una cantidad válida', '', '', '', '', ''],
        ['integer', 'familias_afectadas', 'Número aproximado de familias afectadas', '', 'no', '. >= 0 and . <= 100000', 'Ingrese una cantidad válida', '', '', '', '', ''],
        ['select_multiple grupo_afectado', 'grupos_afectados', 'Grupos afectados', 'Puede seleccionar varias opciones', 'no', '', '', '', '', '', '', ''],
        ['select_one nivel_riesgo', 'riesgo_para_comunidad', 'Nivel de riesgo', '', 'yes', '', '', '', '', '', '', ''],
        ['text', 'recursos_afectados', 'Recursos o servicios afectados', 'Ejemplo: agua, bosque, pesca, suelo o salud', 'no', '', '', '', 'multiline', '', '', ''],
        ['select_one si_no', 'hay_riesgo_sanitario', '¿Existe riesgo sanitario o ambiental?', '', 'no', '', '', '', '', '', '', ''],
        ['text', 'danos_detectados', 'Daños o cambios observados', '', 'no', '', '', '', 'multiline', '', '', ''],
        ['text', 'acciones_tomadas', 'Acciones comunitarias realizadas', '', 'no', '', '', '', 'multiline', '', '', ''],
        ['text', 'autoridad_consultada', 'Autoridad o institución consultada', '', 'no', '', '', '', '', '', '', ''],
        ['select_one si_no', 'requiere_apoyo', '¿Requiere apoyo urgente?', '', 'yes', '', '', '', '', '', '', ''],
        ['text', 'tipo_apoyo', 'Tipo de apoyo solicitado', '', 'no', '', '', '${requiere_apoyo}=\'si\'', 'multiline', '', '', ''],
        ['end_group', '', '', '', '', '', '', '', '', '', '', ''],

        ['begin_group', 'grupo_evidencia', 'Evidencias', '', 'no', '', '', '', 'field-list', '', '', ''],
        ['image', 'foto_1', 'Fotografía principal', 'Evite imágenes con personas sin autorización', 'no', '', '', '', 'annotate', '', '', 'max-pixels=2048'],
        ['image', 'foto_2', 'Fotografía adicional', '', 'no', '', '', '', '', '', '', 'max-pixels=2048'],
        ['audio', 'audio_testimonio', 'Grabación opcional del testimonio', 'Solicite consentimiento previo', 'no', '', '', '', '', '', '', ''],
        ['text', 'evidencia_documental', 'Documento, expediente o referencia', '', 'no', '', '', '', '', '', '', ''],
        ['text', 'observaciones_comunitarias', 'Observaciones adicionales de la comunidad', '', 'no', '', '', '', 'multiline', '', '', ''],
        ['end_group', '', '', '', '', '', '', '', '', '', '', ''],

        ['note', 'nota_final', 'Gracias por registrar la información. Revise los datos antes de enviar.', '', 'no', '', '', '', '', '', '', ''],
    ]

    for fila in filas_survey:
        survey.append(fila)

    choices = libro.create_sheet('choices')
    choices.append(['list_name', 'name', 'label::Spanish'])

    choices_data = {
        'si_no': [('si', 'Sí'), ('no', 'No')],
        'lengua': [('kichwa', 'Kichwa'), ('shuar', 'Shuar'), ('waorani', 'Waorani'), ('achuar', 'Achuar'), ('sapara', 'Sápara'), ('espanol', 'Español'), ('otra', 'Otra')],
        'comunidad': [('santa_maria', 'Santa María'), ('nueva_yarina', 'Nueva Yarina'), ('nuevo_bellavista', 'Nuevo Bellavista'), ('nuevo_libertad', 'Nuevo Libertad'), ('quechua_san_fernando', 'Quechua de San Fernando'), ('nuevo_defensor', 'Nuevo Defensor'), ('otra', 'Otra comunidad')],
        'tipo_alerta': [('mineria', 'Minería ilegal'), ('tala', 'Tala ilegal'), ('contaminacion', 'Contaminación de agua'), ('invasion', 'Invasión territorial'), ('incendio', 'Incendio'), ('deforestacion', 'Deforestación'), ('pesca_ilegal', 'Pesca ilegal'), ('conflicto', 'Conflicto territorial'), ('otro', 'Otro')],
        'estado_alerta': [('pendiente', 'Pendiente'), ('revision', 'En revisión'), ('verificada', 'Verificada'), ('atendida', 'Atendida'), ('descartada', 'Descartada')],
        'fuente_alerta': [('kobo', 'KoboToolbox'), ('comunidad', 'Autoridad comunitaria'), ('testimonio', 'Testimonio directo'), ('comunicado', 'Comunicado oficial'), ('observacion', 'Observación'), ('manual', 'Registro manual')],
        'momento': [('hoy', 'Hoy'), ('reciente', 'En los últimos 7 días'), ('mes', 'En el último mes'), ('historico', 'Hace más de un mes'), ('en_curso', 'Sigue ocurriendo')],
        'frecuencia': [('unica', 'Ocurrió una sola vez'), ('ocasional', 'Ocasional'), ('frecuente', 'Frecuente'), ('continua', 'Continua')],
        'grupo_afectado': [('familias', 'Familias'), ('estudiantes', 'Estudiantes'), ('autoridades', 'Autoridades comunitarias'), ('ninos', 'Niñas y niños'), ('adultos', 'Adultas y adultos mayores'), ('mujeres', 'Mujeres'), ('hombres', 'Hombres'), ('territorio', 'Territorio colectivo'), ('recursos', 'Recursos naturales'), ('otro', 'Otro')],
        'nivel_riesgo': [('bajo', 'Bajo'), ('moderado', 'Moderado'), ('alto', 'Alto'), ('critico', 'Crítico')],
    }
    for list_name, opciones in choices_data.items():
        for nombre, etiqueta in opciones:
            choices.append([list_name, nombre, etiqueta])

    settings = libro.create_sheet('settings')
    settings.append(['form_title', 'form_id', 'version', 'default_language', 'allow_choice_duplicates'])
    settings.append(['Registro territorial ECOS', 'ecos_alerta_comunitaria', '2026120401', 'Spanish', 'no'])

    for hoja_actual in (survey, choices, settings):
        hoja_actual.freeze_panes = 'A2'
        for columna in hoja_actual.columns:
            longitud = max(len(str(celda.value or '')) for celda in columna)
            hoja_actual.column_dimensions[columna[0].column_letter].width = min(max(longitud + 3, 14), 55)

    salida = io.BytesIO()
    libro.save(salida)

    respuesta = HttpResponse(salida.getvalue(), content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    respuesta['Content-Disposition'] = 'attachment; filename="ecos_xlsform_alerta_comunitaria.xlsx"'
    return respuesta
