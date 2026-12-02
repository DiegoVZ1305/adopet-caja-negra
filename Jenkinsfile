// Pruebas de caja negra de Adopet - Jenkins sobre Windows
//
// Este job no mira el codigo de Adopet: lo compila a version web, lo sirve en
// un puerto local y lo prueba con pytest + Playwright solo a traves de la URL.
// Tambien puede probar una app que ya este publicada en otra PC: basta con
// poner su URL en el parametro BASE_URL y se salta la compilacion.
//
// Un caso en rojo deja el build UNSTABLE (amarillo) con el reporte publicado.
// FAILURE (rojo) queda para cuando no se pudo probar nada: sin Python, sin
// navegador, o la URL no responde.
pipeline {
    agent any

    parameters {
        string(
            name: 'BASE_URL',
            defaultValue: '',
            description: 'Vacio: compila Adopet y lo sirve en este Jenkins. Con una URL (http://IP:8090): prueba esa app y no compila nada.'
        )
        string(
            name: 'ADOPET_REPO',
            defaultValue: 'https://github.com/DiegoVZ1305/adopet.git',
            description: 'Repositorio de la app a compilar (solo si BASE_URL esta vacio).'
        )
        string(
            name: 'ADOPET_BRANCH',
            defaultValue: 'main',
            description: 'Rama de la app a compilar (solo si BASE_URL esta vacio).'
        )
        choice(
            name: 'SOLO',
            choices: ['todo', 'unitarias', 'escenarios'],
            description: 'Que pruebas correr.'
        )
    }

    options {
        timestamps()
        timeout(time: 45, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20', artifactNumToKeepStr: '10'))
        disableConcurrentBuilds()
    }

    environment {
        FLUTTER_HOME = 'C:\\src\\flutter'
        JAVA_HOME    = 'C:\\Program Files\\Microsoft\\jdk-21.0.13.21-hotspot'
        PUB_CACHE    = 'C:\\ProgramData\\Jenkins\\caches\\pub-cache'
        // El servicio de Jenkins corre como SYSTEM y no tiene Python en su
        // PATH: se usa la instalacion del usuario por ruta completa.
        PYTHON_EXE   = 'C:\\Users\\Pablo\\AppData\\Local\\Python\\pythoncore-3.14-64\\python.exe'
        // Navegadores de Playwright y cache de pip compartidos entre builds.
        PLAYWRIGHT_BROWSERS_PATH = 'C:\\ProgramData\\Jenkins\\caches\\ms-playwright'
        PIP_CACHE_DIR            = 'C:\\ProgramData\\Jenkins\\caches\\pip'
        PATH         = "${FLUTTER_HOME}\\bin;${PUB_CACHE}\\bin;${JAVA_HOME}\\bin;C:\\Program Files\\Git\\cmd;${PATH}"
        // Igual que en los jobs de Adopet: git rechaza el SDK de Flutter por
        // "dubious ownership" cuando lo lee SYSTEM.
        GIT_CONFIG_COUNT   = '1'
        GIT_CONFIG_KEY_0   = 'safe.directory'
        GIT_CONFIG_VALUE_0 = 'C:/src/flutter'
        FLUTTER_SUPPRESS_ANALYTICS = 'true'
        CI       = 'true'
        // 8095 y no 8080 (Jenkins) ni 8090 (el que se usa a mano).
        APP_PORT = '8095'
    }

    stages {

        stage('Entorno') {
            steps {
                bat '''@echo off
                    if not exist reportes mkdir reportes
                    echo ==== Versiones ====
                    "%PYTHON_EXE%" --version
                    git --version
                '''
            }
        }

        stage('Compilar Adopet (web)') {
            when { expression { return !params.BASE_URL?.trim() } }
            steps {
                dir('adopet-app') {
                    git url: params.ADOPET_REPO, branch: params.ADOPET_BRANCH
                    bat 'flutter --version'
                    bat 'flutter pub get'
                    bat 'flutter build web --release'
                }
            }
        }

        stage('Dependencias de pruebas') {
            steps {
                bat '''@echo off
                    if not exist .venv\\Scripts\\python.exe "%PYTHON_EXE%" -m venv .venv
                    .venv\\Scripts\\python -m pip install -q --disable-pip-version-check -r requirements.txt
                    .venv\\Scripts\\python -m playwright install chromium
                '''
            }
        }

        stage('Pruebas de caja negra') {
            steps {
                script {
                    // Si existe la credencial de la cuenta de prueba, tambien
                    // corren los escenarios con sesion; si no, se saltan.
                    if (hasCuentaDePrueba()) {
                        withCredentials([usernamePassword(
                            credentialsId: 'adopet-cuenta-prueba',
                            usernameVariable: 'ADOPET_CORREO',
                            passwordVariable: 'ADOPET_CONTRASENA'
                        )]) {
                            env.PRUEBAS_STATUS = correrPruebas()
                        }
                    } else {
                        echo 'AVISO: no hay credencial adopet-cuenta-prueba; las pruebas con sesion se saltaran.'
                        env.PRUEBAS_STATUS = correrPruebas()
                    }
                    echo "pytest termino con codigo ${env.PRUEBAS_STATUS}"

                    // 0 = todo en verde; 1 = hay pruebas en rojo; el resto
                    // (2-5) = no se pudo probar (URL caida, error de uso...).
                    if (env.PRUEBAS_STATUS == '1') {
                        unstable('Hay pruebas de caja negra en rojo. Revisa el reporte.')
                    } else if (env.PRUEBAS_STATUS != '0') {
                        error("No se pudieron ejecutar las pruebas (codigo ${env.PRUEBAS_STATUS}).")
                    }
                }
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'reportes/junit.xml'
            script {
                try {
                    cucumber fileIncludePattern: 'cucumber.json',
                             jsonReportDirectory: 'reportes',
                             sortingMethod: 'ALPHABETICAL'
                } catch (ignored) {
                    echo 'AVISO: falta el plugin cucumber-reports.'
                }
                try {
                    publishHTML target: [
                        reportName:            'Reporte caja negra',
                        reportDir:             'reportes',
                        reportFiles:           'reporte.html',
                        keepAll:               true,
                        alwaysLinkToLastBuild: true,
                        allowMissing:          true
                    ]
                } catch (ignored) {
                    echo 'AVISO: falta el plugin htmlpublisher.'
                }
            }
            archiveArtifacts artifacts: 'reportes/**', allowEmptyArchive: true
        }
        success  { echo 'Caja negra: todas las pruebas en verde.' }
        unstable { echo "Caja negra: hay pruebas en rojo. Abre 'Reporte caja negra' o 'Cucumber reports'." }
        failure  { echo 'Caja negra: no se pudo probar. Revisa la etapa en rojo (Python, navegador o URL).' }
    }
}

// ── Helpers ──────────────────────────────────────────────────────────

/// true si esta registrada la credencial de la cuenta de prueba.
boolean hasCuentaDePrueba() {
    try {
        withCredentials([usernamePassword(credentialsId: 'adopet-cuenta-prueba',
                                          usernameVariable: 'U', passwordVariable: 'P')]) {
            return true
        }
    } catch (ignored) {
        return false
    }
}

/// Sirve la app (si hace falta), corre pytest y devuelve su codigo de salida.
///
/// Servidor y pruebas van en el mismo paso: Jenkins mata los procesos que un
/// paso deja vivos al terminar, asi que un servidor lanzado en otro paso
/// estaria muerto cuando empiecen las pruebas.
String correrPruebas() {
    return powershell(returnStatus: true, script: '''
        $ErrorActionPreference = 'Continue'
        New-Item -ItemType Directory -Force reportes | Out-Null

        $url = "$env:BASE_URL".Trim()
        $servidor = $null
        if (-not $url) {
            $web = Join-Path $PWD 'adopet-app\\build\\web'
            $servidor = Start-Process -FilePath $env:PYTHON_EXE -PassThru -WindowStyle Hidden `
                -ArgumentList '-m', 'http.server', $env:APP_PORT, '--bind', '127.0.0.1', '--directory', $web
            $url = "http://127.0.0.1:$env:APP_PORT"
            foreach ($i in 1..30) {
                try { Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 $url | Out-Null; break }
                catch { Start-Sleep -Seconds 1 }
            }
            Write-Host "App servida en $url"
        }

        $argumentos = @(
            "--base-url=$url",
            '--junitxml=reportes/junit.xml',
            '--html=reportes/reporte.html', '--self-contained-html',
            '--cucumberjson=reportes/cucumber.json',
            '--screenshot=only-on-failure', '--output=reportes/capturas'
        )
        if ($env:SOLO -and $env:SOLO -ne 'todo') { $argumentos += @('-m', $env:SOLO) }

        try {
            & .venv\\Scripts\\python -m pytest @argumentos
            $codigo = $LASTEXITCODE
        } finally {
            if ($servidor) { Stop-Process -Id $servidor.Id -Force -ErrorAction SilentlyContinue }
        }
        exit $codigo
    ''').toString()
}
