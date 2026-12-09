pipeline {
    agent {
        kubernetes {
            defaultContainer 'buildah'
            yaml '''
apiVersion: v1
kind: Pod
spec:
  serviceAccountName: deployer          # the least-privilege identity: may only patch Deployments in minigames
  containers:
    - name: buildah
      image: quay.io/buildah/stable
      command: ["sleep"]
      args: ["infinity"]
      env:
        - name: STORAGE_DRIVER
          value: vfs
      securityContext:
        privileged: true                # lab trade-off: lets Buildah build images inside a pod
'''
        }
    }

    options {
        disableConcurrentBuilds()
        timeout(time: 30, unit: 'MINUTES')
    }

    triggers {
        pollSCM('H/5 * * * *')          // check GitHub for new commits about every 5 minutes
    }

    environment {
        REG = 'ghcr.io/iliasiosifidis'
        KUBECTL_VERSION = 'v1.36.8'
    }

    stages {
        stage('Version') {
            steps {
                script {
                    env.TAG = env.GIT_COMMIT.take(7)
                }
                echo "Building version ${env.TAG}"
            }
        }

        stage('Build images') {
            steps {
                sh '''
                    buildah bud -f backend/Containerfile  -t "$REG/mini-games-backend:$TAG"  backend/
                    buildah bud -f frontend/Containerfile -t "$REG/mini-games-frontend:$TAG" frontend/
                '''
            }
        }

        stage('Push to GHCR') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'ghcr',
                                                  usernameVariable: 'GHCR_USER',
                                                  passwordVariable: 'GHCR_TOKEN')]) {
                    sh '''
                        echo "$GHCR_TOKEN" | buildah login -u "$GHCR_USER" --password-stdin ghcr.io
                        buildah push "$REG/mini-games-backend:$TAG"
                        buildah push "$REG/mini-games-frontend:$TAG"
                    '''
                }
            }
        }

        stage('Deploy') {
            steps {
                sh '''
                    curl -fsSLo /usr/local/bin/kubectl "https://dl.k8s.io/release/$KUBECTL_VERSION/bin/linux/amd64/kubectl"
                    chmod +x /usr/local/bin/kubectl

                    kubectl -n minigames set image deployment/backend  backend="$REG/mini-games-backend:$TAG"
                    kubectl -n minigames set image deployment/frontend frontend="$REG/mini-games-frontend:$TAG"

                    kubectl -n minigames rollout status deployment/backend  --timeout=5m
                    kubectl -n minigames rollout status deployment/frontend --timeout=5m
                '''
            }
        }
    }
}