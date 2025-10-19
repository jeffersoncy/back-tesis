from django.shortcuts import render

from django.http.response import JsonResponse
from rest_framework.parsers import JSONParser
from rest_framework.decorators import api_view
import os
import pandas as pd
import json
import joblib

pathArchivos = os.path.join(os.getcwd(), 'archivos')

pathCSV = os.path.join(pathArchivos, 'df_consumo_varObjetivo.csv')
pathJsonColumnas = os.path.join(pathArchivos, 'columnas_ames.json')
pathPipeline = os.path.join(pathArchivos, 'pipeline_ames.pkl')
pathDtypes = os.path.join(pathArchivos, 'dtypes_ames.pkl')

diccionario_deptos = {'Antioquia': 'Antioquia', 'Cundinamarca': 'Cundinamarca', 'Caldas': 'Caldas', 'Valle': 'Valle del Cauca', 'Bolivar': 'Bolívar', 'Santander': 'Santander', 'Atlantico': 'Atlántico', 'Meta': 'Meta', 'Nariño': 'Nariño', 'Risaralda': 'Risaralda', 'Boyaca': 'Boyacá', 'Tolima': 'Tolima', 'Norte de Santander': 'Norte de Santander', 'Cordoba': 'Córdoba', 'Cesar': 'Cesar', 'Sucre': 'Sucre', 'Guaviare': 'Guaviare', 'Cauca': 'Cauca', 'Magdalena': 'Magdalena', 'Quindio': 'Quindío', 'La Guajira': 'La Guajira', 'Caqueta': 'Caquetá', 'Huila': 'Huila', 'Choco': 'Chocó', 'Casanare': 'Casanare', 'Arauca': 'Arauca', 'Putumayo': 'Putumayo', 'Guainia': 'Guainía', 'Amazonas': 'Amazonas', 'San Andres': 'San Andrés', 'Vichada': 'Vichada', 'Vaupes': 'Vaupés'}
diccionario_riesgo = {0:'Muy bajo', 1:'Bajo', 2:'Medio', 3:'Alto',4:'Muy alto'}
diccionario_nivel_educ = {'d2_05_Media': 'd2_05_Media', 'd2_05_Tecnico/Tecnologo': 'd2_05_Tecnico/Tecnologo', 'd2_05_Universitario': 'd2_05_Universitario', 'd2_05_Basica_secundaria': 'd2_05_Basica_secundaria', 'd2_05_Basica_primaria': 'd2_05_Basica_primaria', 'd2_05_Postgrado': 'd2_05_Postgrado', 'd2_05_Ninguno': 'd2_05_Ninguno', 'd2_05_Preescolar': 'd2_05_Preescolar'}

# Create your views here.


#conteo de cada valor en la columna 'frecuencia_consumo' para cada nivel educativo. se utiliza función crosstab de pandas, que crea una tabla de contingencia.
@api_view(['GET'])
def lista_conteo_nivel_edu_marihuana(request):

    filtro1_param = request.query_params.get('value') 
    filtro2_param = request.query_params.get('value')

    data = pd.read_csv(pathCSV)

    if request.method == 'GET':

        tabla_contingencia = pd.crosstab(data[filtro1_param], data[filtro2_param])

        dict_nivel_edu = tabla_contingencia.to_dict()

        # Mapear los nombres de los niveles educativos según el diccionario_nivel_educ
        #diccionario = {diccionario_nivel_educ.get(clave, clave): valor for clave, valor in dict_nivel_edu.items()}

        return JsonResponse(dict_nivel_edu, safe=False)

#conteo de cada valor en la columna 'frecuencia_consumo' para cada nivel educativo. se utiliza función crosstab de pandas, que crea una tabla de contingencia.
@api_view(['GET'])
def lista_conteo_nivel_edu_cocaina(request):

    data = pd.read_csv(pathCSV)

    if request.method == 'GET':

        tabla_contingencia = pd.crosstab(data['d2_05_nivel_educativo_tipo'], data['frecuencia_consumo_cocaina_tipo'])

        dict_nivel_edu = tabla_contingencia.to_dict()

        # Mapear los nombres de los niveles educativos según el diccionario_nivel_educ
        diccionario = {diccionario_nivel_educ.get(clave, clave): valor for clave, valor in dict_nivel_edu.items()}

        return JsonResponse(diccionario, safe=False)


#conteo de cada valor en la columna 'frecuencia_consumo' para cada nivel educativo. se utiliza función crosstab de pandas, que crea una tabla de contingencia.
@api_view(['GET'])
def lista_conteo_nivel_edu_bazuco(request):

    data = pd.read_csv(pathCSV)

    if request.method == 'GET':

        tabla_contingencia = pd.crosstab(data['d2_05_nivel_educativo_tipo'], data['frecuencia_consumo_basuco_tipo'])

        dict_nivel_edu = tabla_contingencia.to_dict()

        # Mapear los nombres de los niveles educativos según el diccionario_nivel_educ
        diccionario = {diccionario_nivel_educ.get(clave, clave): valor for clave, valor in dict_nivel_edu.items()}

        return JsonResponse(diccionario, safe=False)



@api_view(['GET'])
def lista_conteo_depto_v2(request):
    
    data = pd.read_csv(pathCSV)

    if request.method == 'GET':
        data_depto = data['departamento'].value_counts()

        # Se obtenie los 7 principales departamentos
        principales_deptos = data_depto.head(10)
        otros_deptos = data_depto.iloc[10:]

        # Suma el conteo de los departamentos restantes y agrega a la categoría "Otros"
        #otros_count = otros_deptos.sum()
        #principales_deptos['Otros'] = otros_count

        dict_depto = principales_deptos.to_dict()
        diccionario = {diccionario_deptos.get(clave, clave): valor for clave, valor in dict_depto.items()}

        return JsonResponse(diccionario, safe=False)

@api_view(['GET'])
def lista_registros(request):

    consumidores = pd.read_csv(pathCSV)
    
    if request.method == 'GET':
        consumidoresDict = consumidores.to_dict('records')
        return JsonResponse(consumidoresDict, safe=False)
    

@api_view(['GET'])
def lista_conteo_depto(request):
    
    filtro_param = request.query_params.get('value')
    consumidores = pd.read_csv(pathCSV)
    
    if request.method == 'GET':
        num_filtro = get_tipo_riesgo(filtro_param)
        conteo_data = consumidores['departamento'].value_counts()
        if num_filtro != -1:
            conteo_data = consumidores[consumidores['CatRiesgo'] == num_filtro]['departamento'].value_counts()
        dict_data = conteo_data.to_dict()
        nuevo_diccionario = {diccionario_deptos[clave]: valor for clave, valor in dict_data.items()}
        return JsonResponse(nuevo_diccionario, safe=False)
    
def get_tipo_riesgo(prm_filtro):
    if prm_filtro == "riesgo_muy_alto":
        return 4
    elif prm_filtro == "riesgo_alto":
        return 3
    elif prm_filtro == "riesgo_medio":
        return 2
    elif prm_filtro == "riesgo_bajo":
        return 1
    elif prm_filtro == "riesgo_muy_bajo":
        return 0
    else:
        return -1

@api_view(['GET'])
def conteo_riesgo(request):

    consumidores = pd.read_csv(pathCSV)
    
    if request.method == 'GET':
        conteo_data_riesgo = consumidores['CatRiesgo'].value_counts()
        dict_data_riesgo = conteo_data_riesgo.to_dict()
        nuevo_diccionario_riesgo = {diccionario_riesgo[clave]: valor for clave, valor in dict_data_riesgo.items()}
        return JsonResponse(nuevo_diccionario_riesgo, safe=False)
  
@api_view(['POST'])   
def predecir(request):
    
    with open(pathJsonColumnas) as fname:
        pipeline_columnas = json.load(fname)
    
    pipeline = joblib.load(pathPipeline)
    pipeline_dtypes = joblib.load(pathDtypes)
    
    if request.method =='POST':
        data_formulario = JSONParser().parse(request)
        print(data_formulario)
        obs_df = dict_a_df(data_formulario, pipeline_columnas, pipeline_dtypes)
        prediccion = pipeline.predict(obs_df)[0]
        respuesta = {'prediccion':prediccion}
        return JsonResponse(respuesta)


def dict_a_df(obs, columnas, dtypes):
    obs_df = pd.DataFrame([obs])
    for col, dtype in dtypes.items():
        if col in obs_df.columns:
            obs_df[col] = obs_df[col].astype(dtype)
        else:
            obs_df[col] = None
    return obs_df
       

def lista_conteo_riesgo_edad():

    consumidores = pd.read_csv(pathCSV)

    if request.method == 'GET':
        


