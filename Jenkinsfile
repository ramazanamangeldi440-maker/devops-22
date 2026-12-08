pipeline {
    agent any

    options {
        skipDefaultCheckout()
        disableConcurrentBuilds()
        skipStagesAfterUnstable()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv .venv
                    .venv/bin/python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Unit Tests') {
            steps {
                sh '''
                    .venv/bin/python -m pytest -v \
                    --cov=src \
                    --cov-report=xml \
                    --junitxml=test-results.xml
                '''
            }
            post {
                always {
                    junit 'test-results.xml'
                }
            }
        }

        stage('Static Code Analysis') {
            steps {
                script {
                    def scannerHome = tool 'SonarScanner'

                    withSonarQubeEnv('SonarQube') {
                        sh "${scannerHome}/bin/sonar-scanner"
                    }
                }
            }
        }

        stage('Quality Gate') {
            steps {
                timeout(time: 10, unit: 'MINUTES') {
                    script {
                        def qg = waitForQualityGate()

                        if (qg.status != 'OK') {
                            error "Quality Gate failed: ${qg.status}"
                        }
                    }
                }
            }
        }
        stage('Build') {
            steps {
                sh 'python3 -m compileall src'
                sh 'python3 -m zipfile -c devops-22.zip src Dockerfile'

                archiveArtifacts artifacts: 'devops-22.zip',
                                 fingerprint: true

                stash name: 'docker-source',
                      includes: 'src/**,Dockerfile',
                      excludes: '**/__pycache__/**'
            }
        }

        stage('Docker') {
            agent {
                label 'windows-docker'
            }

            stages {
                stage('Docker Build') {
                    steps {
                        deleteDir()
                        unstash 'docker-source'

                        bat 'docker version'
                        bat 'docker build -t devops-22:ci-%BUILD_NUMBER% .'
                    }
                }

                stage('Docker Run') {
                    steps {
                        bat 'docker run --rm devops-22:ci-%BUILD_NUMBER%'
                    }
                }
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: All checks passed!'
        }

        failure {
            echo 'FAILED: Check the pipeline results!'
        }

        always {
            archiveArtifacts artifacts: 'coverage.xml,test-results.xml',
                             allowEmptyArchive: true
        }
    }
}