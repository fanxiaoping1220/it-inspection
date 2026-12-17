FROM eclipse-temurin:21-jre-jammy
WORKDIR /app
COPY it-inspection-server-1.0.0-SNAPSHOT.jar /app/app.jar
EXPOSE 18090
ENTRYPOINT ["java","-Xms256m","-Xmx512m","-jar","/app/app.jar"]
