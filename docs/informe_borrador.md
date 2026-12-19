# Borrador del Informe – TI3062_U4_ES07
> Los textos entre [CORCHETES] los completan ustedes (nombres, repo, capturas, resultados reales). Los pasos 1–3 y 6 ya están redactados para adaptar; 4 y 5 dependen de su despliegue real. Formato final: PDF, Arial/Calibri 11, 8–12 págs. sin portada ni referencias.

## Portada
Informe de Proyecto: Plataforma DevSecOps Multi-AZ para FinLogix Austral SpA · TI3062 Gestión de la Seguridad de la Información · Integrantes: [Apellido1, Apellido2, Apellido3] · Fecha: [dd/mm/2026] · Repositorio: [URL GitHub]

## Introducción
Propósito: rediseñar, automatizar, asegurar y validar en AWS la plataforma LogixPortal/LogixPay-API de FinLogix Austral SpA mediante CloudFormation y GitHub Actions. Alcance: arquitectura de tres planos (aplicación, infraestructura, DevSecOps), controles NIST SP 800-53 Rev. 5 y evaluación bajo Gobierno TI y Ley 21.663. Escenario: servidor único manual, secretos en código, dos incidentes (filtración de credenciales y caída de 6 h).

## Paso 1 – Análisis y requerimientos (4.1.1)
**Actores:** transportistas, clientes corporativos, desarrolladores/operadores, auditores. **Procesos afectados:** emisión de liquidaciones, validación de guías electrónicas, autorización de pagos.

**Características clave:** (1) servicio financiero crítico con datos de liquidaciones de terceros; (2) punto único de falla (1 servidor); (3) secretos expuestos en el repositorio; (4) despliegue manual sin trazabilidad; (5) exigencia de continuidad en horario punta.

| ID | Requerimiento funcional |
|---|---|
| RF1 | Portal web (/) que consume la API |
| RF2 | GET /health para el balanceador |
| RF3 | POST /api/v1/auth/login emite token JWT |
| RF4 | GET /api/v1/liquidaciones solo con token válido |

| ID | Requerimiento no funcional | Métrica |
|---|---|---|
| RNF1 | Sin credenciales en código/Dockerfile | 0 hallazgos Gitleaks |
| RNF2 | Alta disponibilidad Multi-AZ | Servicio continuo con 1 AZ caída |
| RNF3 | Cifrado en reposo y en tránsito hacia S3/secretos | SSE + TLS obligatorio |
| RNF4 | Mínimo privilegio y segmentación | Nodos solo accesibles desde el ALB |
| RNF5 | Auditoría centralizada | CloudTrail activo con validación |
| RNF6 | Recuperación | RTO ≤ [5 min]; RPO ≤ [24 h] (definir) |
| RNF7 | Rendimiento | Respuesta /health < 500 ms |

**Dependencias críticas:** VPC/subredes, ALB, Secrets Manager, registro de imágenes (GHCR), GitHub Actions, credenciales AWS Academy. **Limitaciones:** créditos y sesiones temporales de AWS Academy (sin NAT, sin dominio/ACM, rol IAM restringido), NIST SP 800-53, Ley 21.663.

## Paso 2 – Selección tecnológica (4.1.2)
| Criterio | AWS | Microsoft Azure |
|---|---|---|
| IaC | CloudFormation nativo | ARM/Bicep |
| Contenedores/cómputo | EC2 + Docker, ECS | VM, ACI, AKS |
| Secretos | Secrets Manager / SSM | Key Vault |
| Alta disponibilidad | ALB + Multi-AZ | Load Balancer/App Gateway + zonas |
| Auditoría | CloudTrail | Activity Log/Monitor |
| Costo/acceso | Cuenta AWS Academy (créditos) | [Sin entorno equivalente provisto] |
| Riesgos | Vendor lock-in; sesión Academy temporal | Curva de aprendizaje; sin entorno del curso |

**Decisión:** AWS: entorno oficial del curso, servicios nativos para cada requisito (CloudFormation, ALB, IAM, Secrets Manager, S3, CloudTrail), alineamiento NIST y Gobierno TI; contenedores Docker + IaC mantienen la portabilidad.

## Paso 3 – Controles NIST (4.1.3)
Componentes con control de acceso: administradores, roles de servicio (instance profile), pipeline CI/CD, frontend, endpoints API, almacén de secretos, bucket S3.

| Control | Riesgo mitigado | Punto de aplicación | Capa |
|---|---|---|---|
| AC-2/AC-3/AC-6 (cuentas, cumplimiento de acceso, mínimo privilegio) | Abuso de privilegios, acciones no autorizadas | Rol IAM de instancia: solo GetSecretValue sobre 2 secretos y S3 del bucket | Identidad |
| IA-2/IA-5 (autenticación, gestión de autenticadores) | Filtración de credenciales | Secrets Manager con generación automática; JWT con expiración 15 min; MFA en cuenta administradora [evidenciar] | Identidad/Aplicación |
| SC-7 (protección de límites) | Acceso directo a nodos | SG encadenados Internet→ALB→nodos | Red |
| SC-28 / SC-8 (cifrado en reposo/tránsito) | Exposición de datos | EBS cifrado, S3 SSE + política TLS-only, secretos cifrados | Proveedor cloud |
| AU-2/AU-12 (auditoría) | Falta de trazabilidad | CloudTrail multi-región con validación de logs; logs ALB y S3 | Proveedor cloud |
| CM-6/CM-7 (configuración/mínima funcionalidad) | Contenedores vulnerables | Docker no-root, `--read-only`, `--cap-drop ALL`, imagen mínima; IMDSv2 | Aplicación |
| SA-11/RA-5 (pruebas y escaneo) | Código/IaC inseguro | Gitleaks, Checkov/cfn-lint, Trivy en pipeline | Aplicación (pipeline) |

Integración por capas: **Identidad** (IAM, secretos, MFA), **Red** (VPC, SG encadenados, ALB), **Aplicación** (contenedores endurecidos, JWT, pipeline con gates), **Proveedor cloud** (cifrado, CloudTrail, versionamiento S3).

## Paso 4 – Implementación (4.1.4)
[Diagrama de arquitectura] · Descripción: VPC 10.20.0.0/16, 2 subredes (AZ a/b), ALB con reglas `/`→frontend y `/api/*`,`/health`→backend, 2 nodos EC2 (uno por AZ), Secrets Manager, S3 cifrado/versionado, CloudTrail. 
Evidencias a insertar: (a) extractos de `infra/template.yaml` y del workflow (≤20 líneas), (b) pipeline verde con los 3 gates, (c) stack `CREATE_COMPLETE`, (d) respuesta de `/`, `/health`, `/api/v1/liquidaciones` por DNS del ALB, (e) SG y rol IAM en consola, (f) MFA habilitado.

## Paso 5 – Validación (4.1.5)
| # | Prueba | Resultado esperado | Resultado obtenido | Control NIST |
|---|---|---|---|---|
| 1 | Commit con secreto / 0.0.0.0/0:22 | Pipeline bloqueado, sin deploy | [captura] | SA-11, RA-5, CM-6 |
| 2 | Detener nodo de una AZ | Servicio continuo vía nodo restante | [captura bucle curl] | CP-10, SC-5 |
| 3 | Acceso directo a IP del nodo; acciones IAM prohibidas | Timeout / AccessDenied | [captura] | SC-7, AC-3, AC-6 |
| 4 | Eventos CloudTrail (CreateStack, GetSecretValue, StopInstances) | Eventos registrados | [captura] | AU-2, AU-12 |
Contrastar cada resultado con RNF1–RNF5 y registrar desviaciones reales (ej. rol Academy más amplio que el de mínimo privilegio).

## Paso 6 – Evaluación final (4.1.6)
**CIA:** Confidencialidad (secretos fuera del código, cifrado, SG); Integridad (JWT, versionamiento S3, validación de logs CloudTrail); Disponibilidad (2 AZ, health checks, failover probado).

**Riesgos residuales:** (1) HTTP sin TLS en el ALB (sin dominio/ACM) → intercepción de tokens; (2) ausencia de WAF L7 → ataques OWASP; (3) una sola región → caída regional; (4) rotación manual de secretos; (5) IP pública en nodos (sin NAT); (6) CMK propia no usada (SSE gestionado por AWS).

**Gobierno TI:** coherencia con gestión de identidad, monitoreo, respaldo (S3 versionado), continuidad (RTO/RPO), ISO/IEC 27001 (A.5.15 control de acceso, A.8.15 registro, A.8.24 criptografía, A.5.30 continuidad) y Ley 21.663 (gestión de riesgos, reporte de incidentes al CSIRT, medidas técnicas proporcionales).

**Mejoras (3, con evidencia del proyecto):**
1. HTTPS con ACM + Route 53 y redirección 80→443; WAF administrado en el ALB (resuelve riesgos 1 y 2).
2. Rotación automática de secretos (Secrets Manager rotation), CMK con KMS, GuardDuty y alarmas CloudWatch sobre CloudTrail.
3. **Multicloud/portabilidad:** las imágenes Docker son agnósticas y la infraestructura está en IaC; replicar en Azure (Container Apps + Key Vault, plantilla Bicep/Terraform) con DNS ponderado para failover entre proveedores, mitigando Vendor Lock-In y riesgo de región única.

## Conclusiones
[Aprendizajes del equipo; elementos críticos (secretos, segmentación, pruebas de failover); relevancia para FinLogix.]

## Referencias
CSIRT Gobierno de Chile (2023); Gobierno de Chile (2017) Política Nacional de Ciberseguridad 2017–2022; Gobierno de Chile (2022) Estrategia de Gobierno Digital; NIST (2020) SP 800-53 Rev. 5; Ley N° 21.663 Marco de Ciberseguridad; AWS Well-Architected Framework (Security & Reliability); ISO/IEC 27001:2022.
