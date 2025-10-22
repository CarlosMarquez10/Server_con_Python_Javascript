import sys
import json
import numpy as np
import pandas as pd

def limpiar_numero(valor):
    """Convierte valores con formato europeo (comas) a float"""
    if isinstance(valor, str):
        # Eliminar espacios y reemplazar comas por puntos
        valor = valor.strip().replace('.', '').replace(',', '.')
    try:
        return float(valor)
    except:
        return np.nan

def analizar_csv(ruta_csv, accion_especifica=None):
    try:
        # Leer el CSV
        df = pd.read_csv(ruta_csv, sep=None, engine='python')
        
        # Limpiar nombres de columnas
        df.columns = df.columns.str.strip()
        
        # Convertir columnas numéricas
        columnas_numericas = ['Final', 'Máximo', 'Mínimo', 'Volumen', 'Efectivo']
        for col in columnas_numericas:
            if col in df.columns:
                df[col] = df[col].apply(limpiar_numero)
        
        # Si se solicita una acción específica
        if accion_especifica:
            accion_data = df[df['Nombre'].str.upper() == accion_especifica.upper()]
            if accion_data.empty:
                return {
                    'error': f'Acción {accion_especifica} no encontrada',
                    'acciones_disponibles': df['Nombre'].tolist()
                }
            
            row = accion_data.iloc[0]
            return {
                'nombre': row['Nombre'],
                'precio_final': float(row['Final']),
                'precio_maximo': float(row['Máximo']),
                'precio_minimo': float(row['Mínimo']),
                'volumen': float(row['Volumen']),
                'efectivo': float(row['Efectivo']),
                'volatilidad_porcentual': round(((row['Máximo'] - row['Mínimo']) / row['Final']) * 100, 2),
                'rango_variacion': round(row['Máximo'] - row['Mínimo'], 2)
            }
        
        # Análisis general con NumPy
        precios_finales = df['Final'].values
        volumenes = df['Volumen'].values
        efectivos = df['Efectivo'].values
        
        # Calcular volatilidad para cada acción
        df['Volatilidad_%'] = ((df['Máximo'] - df['Mínimo']) / df['Final']) * 100
        
        resultado = {
            'total_acciones': len(df),
            'estadisticas_precios': {
                'promedio': round(float(np.mean(precios_finales)), 2),
                'mediana': round(float(np.median(precios_finales)), 2),
                'desviacion_estandar': round(float(np.std(precios_finales)), 2),
                'minimo': round(float(np.min(precios_finales)), 2),
                'maximo': round(float(np.max(precios_finales)), 2)
            },
            'estadisticas_volumen': {
                'promedio': round(float(np.mean(volumenes)), 2),
                'total': round(float(np.sum(volumenes)), 2),
                'mediana': round(float(np.median(volumenes)), 2)
            },
            'estadisticas_efectivo': {
                'total': round(float(np.sum(efectivos)), 2),
                'promedio': round(float(np.mean(efectivos)), 2)
            },
            'top_5_precio_alto': df.nlargest(5, 'Final')[['Nombre', 'Final']].to_dict('records'),
            'top_5_volumen': df.nlargest(5, 'Volumen')[['Nombre', 'Volumen']].to_dict('records'),
            'top_5_volatilidad': df.nlargest(5, 'Volatilidad_%')[['Nombre', 'Volatilidad_%']].to_dict('records'),
            'correlaciones': {
                'precio_volumen': round(float(np.corrcoef(precios_finales, volumenes)[0, 1]), 3),
                'precio_efectivo': round(float(np.corrcoef(precios_finales, efectivos)[0, 1]), 3)
            }
        }
        
        return resultado
        
    except Exception as e:
        return {'error': str(e)}

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(json.dumps({'error': 'No se proporcionó la ruta del CSV'}))
        sys.exit(1)
    
    ruta_csv = sys.argv[1]
    accion = sys.argv[2] if len(sys.argv) > 2 else None
    
    resultado = analizar_csv(ruta_csv, accion)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))