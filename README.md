# bcraapi: Python API for BCRA (Banco Central de la República Argentina)
![Tests](https://github.com/Jaldekoa/BCRA-Wrapper/actions/workflows/python-package.yml/badge.svg)

bcraapi is a Python wrapper for BCRA APIs provided by Banco Central de la República Argentina itself.
It makes use of requests and pandas and returns the data in a pandas DataFrame.

The BCRA API does not require tokens or registration, so do not hesitate to use it.

## Installation
```commandline
pip install bcraapi
```

## APIs of the BCRA

- ### Estadísticas cambiarias v1.0
You will be able to access to resources related to exchange rate information published by the BCRA.

- ### Cheques denunciados v1.0
You will be able to consult reported, lost, stolen or adulterated checks. The information available here is provided by the financial entities operating in the country and is published without alterations.

- ###  Estadísticas monetarias y principales variables v4.0 
You will be able to access resources related to the main and monetary variables information published by the BCRA. 

- ### Central de Deudores v1.0
You will be able to access resources related to the main variables information published by the BCRA.

- ### Régimen de Transparencia v1.0
You will be able to access standardized information that financial entities must publish according to BCRA regulations. It allows consulting products, interest rates, commissions, and other regulated data.

- ### Estadísticas del Sector Externo – Evolución del mercado de cambios v1.0
You will be able to access monthly statistics on the foreign exchange market published by the BCRA, by concept and by sector.

---

## API Cheques denunciados v1.0
### Entidades
Method to obtain the list of all the banking entities in the country with their respective entity code.

```python
from bcraapi import cheques

df = cheques.entidades()
```
#### Returns 
DataFrame with the list of all the banking entities in the country with their respective entity code.


### Denunciados
Method to know if a check from a certain entity is registered as reported or not.

```python
from bcraapi import cheques

df = cheques.denunciados(codigo_entidad=11, numero_cheque=20377516)
```
#### Args
| Parameter        | Type  | Description                                                      |
| ---------------- | ----- | ---------------------------------------------------------------- |
| `codigo_entidad` | `int` | ID of the financial entity. It can be queried via `entidades()`. |
| `numero_cheque`  | `int` | Corresponds to the check number to be consulted.                 |

#### Returns 
DataFrame with the result if a check is registered as reported or not.

---

## API Estadísticas v4.0
### Metodología
Method for obtaining the methodologies corresponding to each reported variable published by the BCRA.

```python
from bcraapi import estadisticas

df = estadisticas.metodologia()
```

#### Args
| Parameter    | Type  | Description                 |
| ------------ | ----- | --------------------------- |
| `idvariable` | `int` | ID of the desired variable. |

#### Keyword Args
| Parameter | Type  | Description                                                                         |
| --------- | ----- | ----------------------------------------------------------------------------------- |
| `desde`   | `str` | The start date of the range to be queried, **it must be in the format YYYY-MM-DD**. |
| `hasta`   | `str` | The end date of the range to be queried, it **must be in the format YYYY-MM-DD**.   |
| `offset`  | `int` | Records to discard for paging. Default: 0.                                          |
| `limit`   | `int` | Records to be returned by the service. The maximum value is 3000. Default: 1000.    |

#### Returns 
DataFrame with the methodology corresponding to the reported variable.

### Datos de Variables Monetarias
Method for obtaining the evolution of values for the monetary variable within a date range.

```python
from bcraapi import estadisticas

df = estadisticas.datos_monetarias(id_variable=1, desde="2024-02-01", hasta="2024-02-05", limit=1000, offset=0)
```

#### Args
| Parameter     | Type  | Description                              |
| ------------- | ----- | ---------------------------------------- |
| `id_variable` | `int` | ID of the desired variable. **Required** |

#### Keyword Args
| Parameter | Type  | Description                                                                         |
| --------- | ----- | ----------------------------------------------------------------------------------- |
| `desde`   | `str` | The start date of the range to be queried, **it must be in the format YYYY-MM-DD**. |
| `hasta`   | `str` | The end date of the range to be queried, **it must be in the format YYYY-MM-DD**.   |
| `offset`  | `int` | Records to discard for paging. Default: 0.                                          |
| `limit`   | `int` | Records to be returned by the service. The maximum value is 3000. Default: 1000.    |

#### Returns 
DataFrame with the values for the selected variable and date range.

### Monetarias
Method for obtaining a list of all monetary variables published by the BCRA.

```python
from bcraapi import estadisticas

df = estadisticas.monetarias(id_variable=1, limit=1000, offset=0)
```

#### Keyword Args
| Parameter          | Type  | Description                                                                                                    |
| ------------------ | ----- | -------------------------------------------------------------------------------------------------------------- |
| `id_variable`      | `int` | **Optional**. ID of the desired variable.                                                                      |
| `categoria`        | `str` | Indicates the classification of the monetary variable. It is not necessary to enter the entire text.           |
| `tipo_serie`       | `str` | It corresponds to the economic characterization of the variable. It is not necessary to enter the entire text. |
| `periodicidad`     | `str` | Frequency: daily D, monthly M, quarterly T (or Q).                                                             |
| `unidad_expresion` | `str` | Unit of measurement for the economic variable. It is not necessary to enter the entire text.                   |
| `offset`           | `int` | Records to discard for paging. Default: 0.                                                                     |
| `limit`            | `int` | Records to be returned by the service. The maximum value is 3000. Default: 1000.                               |

#### Returns 
DataFrame with the values for the selected variable and date range.

---

## API Estadísticas Cambiarias v1.0
### Maestro de monedas
Method to obtain the list of all ISO currencies in force, with their respective denominations.
denomination.

```python
from bcraapi import estadisticascambiarias

df = estadisticascambiarias.maestros_divisas()
```
#### Returns 
DataFrame with the list of currencies of the BCRA.

### Cotizaciones por fecha
Method to obtain the list of all current foreign exchange rates published by the BCRA for a given date (yyyy-MM-dd).
BCRA for a given date. If no date is entered, the last existing quote will be returned.
the last existing quotation will be returned.

```python
from bcraapi import estadisticascambiarias

df = estadisticascambiarias.cotizaciones(fecha="2024-06-12")
```

### Args
| Parameter | Type  | Description                                                               |
| --------- | ----- | ------------------------------------------------------------------------- |
| `fecha`   | `str` | Date of the data to be consulted, it must have the format **YYYY-MM-DD**. |

#### Returns 
DataFrame with the values for the selected date.

### Evolución de moneda
Method to obtain the price evolution of a currency (ISO) in a particular date range.
If the date from and date to parameters are not entered, the last existing quote will be returned.
the last existing quote will be returned.

```python
from bcraapi import estadisticascambiarias

df = estadisticascambiarias.cotizaciones_moneda(moneda="USD")
```

### Args
| Parameter     | Type  | Description                                                                                    |
| ------------- | ----- | ---------------------------------------------------------------------------------------------- |
| `moneda`      | `str` | ISO currency. **This parameter is required**                                                   |
| `fecha_desde` | `str` | The start date of the range to be queried, **it must be in the format YYYY-MM-DD**.            |
| `fecha_hasta` | `str` | The end date of the range to be queried, **it must be in the format YYYY-MM-DD**.              |
| `limit`       | `int` | Maximum amount to be returned per application. **Must be greater than 10 and less than 1000**. |
| `ofset`       | `int` | Exclude from the answer the first N elements of the contributions to be refunded..             |

#### Returns 
Datarame with the evolution of the exchange rate of a currency.

---

## API Central de Deudores v1.0
### Deudas 
Method to obtain the credit situation, amount of debt, days in arrears and observations corresponding to the last period reported by the entities to the BCRA.

```python
from bcraapi import centraldeudores

df = centraldeudores.deudas(30500010912)
```

### Args
| Parameter        | Type  | Description                                                      |
| ---------------- | ----- | ---------------------------------------------------------------- |
| `identificacion` | `str` | Corresponds to CUIT/CUIL/CDI, **it must be 11 characters long**. |

#### Returns 
DataFrame with the credit situation, amount of debt, days in arrears and observations corresponding to the last period reported by the entities to the BCRA.


### Deudas Históricas
Method to obtain the credit situation for the last 24 months.

```python
from bcraapi import centraldeudores

df = centraldeudores.deudas_historicas(30500010912)
```

### Args
| Parameter        | Type  | Description                                                      |
| ---------------- | ----- | ---------------------------------------------------------------- |
| `identificacion` | `str` | Corresponds to CUIT/CUIL/CDI, **it must be 11 characters long**. |

#### Returns 
DataFrame with the credit situation for the last 24 months.

### Cheques Rechazados
Method to obtain the rejected checks with their corresponding reasons.

```python
from bcraapi import centraldeudores

df = centraldeudores.cheques_rechazados(30717283186)
```

### Args
| Parameter        | Type  | Description                                                      |
| ---------------- | ----- | ---------------------------------------------------------------- |
| `identificacion` | `str` | Corresponds to CUIT/CUIL/CDI, **it must be 11 characters long**. |

#### Returns 
DataFrame with the rejected checks with their corresponding reasons.

---

## API Régimen de Transparencia v1.0 

Authentication is **not required** for any endpoint in this API.

### Cajas de ahorros 

Method to obtain the complete list of savings accounts (cajas de ahorro) or filter by a specific financial entity.

```python
from bcraapi import transparencia

df = transparencia.cajas_ahorros(codigo_entidad=11)
```

#### Keyword Args

| Parameter        | Type  | Description                                                    |
| ---------------- | ----- | -------------------------------------------------------------- |
| `codigo_entidad` | `int` | **Optional**. ID of the financial entity assigned by the BCRA. |

#### Returns

DataFrame with the details of the financial entity, report date, and whether it uses a simplified due diligence onboarding process (`procesoSimplificadoDebidaDiligencia`).

### Paquetes de productos 

Method to obtain the complete list of product bundles (paquetes de productos) or filter them by a specific entity.

```python
from bcraapi import transparencia

df = transparencia.paquetes_productos(codigo_entidad=14)
```

#### Keyword Args

| Parameter        | Type  | Description                                                    |
| ---------------- | ----- | -------------------------------------------------------------- |
| `codigo_entidad` | `int` | **Optional**. ID of the financial entity assigned by the BCRA. |

#### Returns

DataFrame including bundle name, segment (e.g., Básico, Premium), participating products, maximum monthly maintenance commission (`comisionMaximaMantenimiento`), age/income requirements, validity territory, and additional information.

### Plazos fijos 

Method to obtain the complete list of fixed-term deposits (plazos fijos) or filter by a specific entity.

```python
from bcraapi import transparencia

df = transparencia.plazos_fijos(codigo_entidad=303)

```

#### Keyword Args

| Parameter        | Type  | Description                                                    |
| ---------------- | ----- | -------------------------------------------------------------- |
| `codigo_entidad` | `int` | **Optional**. ID of the financial entity assigned by the BCRA. |

#### Returns

DataFrame containing full type name, currency denomination (e.g., Pesos, USD, UVAs), minimum investment amount/days, acquisition channels (e.g., Home banking, ATM), minimum annual effective rate (`tasaEfectivaAnualMinima`), and offer validity territory.

### Préstamos prendarios 

Method to obtain the complete list of pledge loans (préstamos prendarios) or filter them by a specific entity.

```python
from bcraapi import transparencia

df = transparencia.prestamos_prendarios(codigo_entidad=7)
```

#### Keyword Args

| Parameter        | Type  | Description                                                    |
| ---------------- | ----- | -------------------------------------------------------------- |
| `codigo_entidad` | `int` | **Optional**. ID of the financial entity assigned by the BCRA. |

#### Returns

DataFrame outlining loan limits, evaluation rules (e.g., `relacionMontoTasacion`), maximum repayment terms, beneficiary profile, early cancellation fee, maximum annual effective rate, maximum total financial cost (`costoFinancieroEfectivoTotalMaximo`), initial installment per $10,000, and target funds use.

### Préstamos hipotecarios 

Method to obtain the complete list of mortgage loans (préstamos hipotecarios) or filter them by a specific entity.

```python
from bcraapi import transparencia

df = transparencia.prestamos_hipotecarios(codigo_entidad=7)
```

#### Keyword Args

| Parameter        | Type  | Description                                                    |
| ---------------- | ----- | -------------------------------------------------------------- |
| `codigo_entidad` | `int` | **Optional**. ID of the financial entity assigned by the BCRA. |


#### Returns

DataFrame outlining target funds use (e.g., main residence, construction, improvement), loan boundaries, maximum terms, required income, maximum annual effective rate, financial cost, initial installment per $100,000, and rate adjustment rules.

### Préstamos personales 

Method to obtain the complete list of personal loans (préstamos personales) or filter them by a specific entity.

```python
from bcraapi import transparencia

df = transparencia.prestamos_personales(codigo_entidad=55236)
```

#### Keyword Args

| Parameter        | Type  | Description                                                    |
| ---------------- | ----- | -------------------------------------------------------------- |
| `codigo_entidad` | `int` | **Optional**. ID of the financial entity assigned by the BCRA. |


#### Returns

DataFrame outlining minimum/maximum loanable amount, currency denomination, monthly income and job seniority requirements, maximum age, installment-to-income ratio (`relacionCuotaIngreso`), beneficiary segment, early cancellation charge, maximum annual effective rate, total financial cost, initial installment per $10,000, and validity region.

### Tarjetas de crédito 

Method to obtain the complete list of credit cards (tarjetas de crédito) or filter them by a specific entity.

```python
from bcraapi import transparencia

df = transparencia.tarjetas_credito(codigo_entidad=341)
```

#### Keyword Args

| Parameter        | Type  | Description                                                    |
| ---------------- | ----- | -------------------------------------------------------------- |
| `codigo_entidad` | `int` | **Optional**. ID of the financial entity assigned by the BCRA. |

#### Returns

DataFrame with credit card full/short name, maximum monthly maintenance commission, maximum renewal fee (`comisionMaximaRenovacion`), maximum financing/cash-advance annual effective interest rates, income/seniority requirements, commercial segment (e.g., Gold, Platinum, Black), and validity territory.

---

## API Estadísticas del Sector Externo – Evolución del mercado de cambios v1.0

Monthly data, available from January 2003 (`200301`) to the last published month.

`sectores()`, `mercado()` and `balance()` return a tree of concepts as a flat DataFrame with one row per concept. Two columns describe the position in the tree: `nivel` (1 for the roots of the response) and `codigoPadre` (code of the parent concept, null for the roots).

**Do not add up the whole `monto` column**, because the amount of a parent concept already takes its children into account:

| Function     | Unit of `monto` | Sign of the outflows | `monto` of a parent concept                                       |
| ------------ | --------------- | -------------------- | ----------------------------------------------------------------- |
| `sectores()` | USD             | Negative             | Sum of its children                                               |
| `mercado()`  | Millions of USD | Negative             | Sum of its children                                               |
| `balance()`  | Millions of USD | Positive             | Net amount: inflows minus outflows, where it is split into both   |

### Sectores
Method to obtain the tree of concepts of each sector for a given month.

```python
from bcraapi import indicadorescambiarios

df = indicadorescambiarios.sectores(periodo="202609", codigo_sector=10, codigo_concepto=1001)
```

#### Args
| Parameter         | Type           | Description                                                                              |
| ----------------- | -------------- | ---------------------------------------------------------------------------------------- |
| `periodo`         | `str` or `int` | Month to be queried, **it must be in the format YYYYMM**. **Required**                   |
| `codigo_sector`   | `int`          | **Optional**. Code of the sector. It can be queried via `maestro_sectores()`.            |
| `codigo_concepto` | `int`          | **Optional**. Code of the concept to start from. All of its descendants are returned.    |

#### Returns
DataFrame with the columns `periodo`, `sector`, `codigo`, `descripción`, `monto` (in USD), `nivel` and `codigoPadre`. It is empty if there is no data.

In the data observed, sector `0` is the total of the other sectors (this is not documented by the BCRA), so exclude it before adding up sectors.

### Maestro de sectores
Method to obtain the list of all the sectors with their respective code.

```python
from bcraapi import indicadorescambiarios

df = indicadorescambiarios.maestro_sectores()
```

#### Returns
DataFrame with the columns `codigo` and `descripcion`.

### Mercado
Method to obtain the tree of concepts of the foreign exchange market (Mercado de Cambios) for a given month.

```python
from bcraapi import indicadorescambiarios

df = indicadorescambiarios.mercado(periodo="202609")
```

#### Args
| Parameter         | Type           | Description                                                                              |
| ----------------- | -------------- | ---------------------------------------------------------------------------------------- |
| `periodo`         | `str` or `int` | Month to be queried, **it must be in the format YYYYMM**. **Required**                   |
| `codigo_concepto` | `int`          | **Optional**. Code of the concept to start from. All of its descendants are returned.    |

#### Returns
DataFrame with the columns `periodo`, `codigo`, `descripción`, `monto` (in millions of USD), `nivel` and `codigoPadre`. It is empty if the concept does not exist. For a month without published data, the API may return the concepts with an amount of 0.

### Balance
Method to obtain the tree of concepts of the foreign exchange balance (Balance Cambiario) for a given month.

```python
from bcraapi import indicadorescambiarios

df = indicadorescambiarios.balance(periodo="202609")
```

#### Args
| Parameter         | Type           | Description                                                                              |
| ----------------- | -------------- | ---------------------------------------------------------------------------------------- |
| `periodo`         | `str` or `int` | Month to be queried, **it must be in the format YYYYMM**. **Required**                   |
| `codigo_concepto` | `int`          | **Optional**. Code of the concept to start from. All of its descendants are returned.    |

#### Returns
DataFrame with the columns `periodo`, `codigo`, `descripción`, `monto` (in millions of USD), `nivel` and `codigoPadre`. It is empty if the concept does not exist. For a month without published data, the API may return the concepts with an amount of 0.

### Conceptos
Method to obtain the list of all the concepts, grouped by type (Balance Cambiario, MC por Sector and Mercado de Cambios).

```python
from bcraapi import indicadorescambiarios

df = indicadorescambiarios.conceptos()
```

#### Returns
DataFrame with the columns `tipo`, `id` and `descripcion`. The same `id` appears in several types, so a concept is only identified by `tipo` and `id` together.

---

## API Documentation:
- [APIs del Banco Central](https://www.bcra.gob.ar/BCRAyVos/catalogo-de-APIs-banco-central.asp)
- [API Estadísticas Cambiarias v1.0](https://www.bcra.gob.ar/Catalogo/apis.asp?fileName=estadisticascambiarias-v1&sectionName=estadisticascambiarias)
- [API Cheques v1.0](https://www.bcra.gob.ar/Catalogo/apis.asp?fileName=cheques-v1&sectionName=Cheques)
- [API Estadísticas v4.0](https://www.bcra.gob.ar/Catalogo/apis.asp?fileName=principales-variables-v3&sectionName=Estad%EDsticas)
- [API Central de Deudores v1.0](https://www.bcra.gob.ar/Catalogo/apis.asp?fileName=central-deudores-v1&sectionName=Central%20de%20Deudores)
- [API Régimen de Transparencia v1.0](https://www.bcra.gob.ar/documentacion-apis/?fileName=regimen-transparencia-v1)
- [API Estadísticas del Sector Externo – Evolución del mercado de cambios v1.0](https://www.bcra.gob.ar/documentacion-apis/?fileName=indicadorescambiarios-v1)