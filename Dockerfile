FROM gcc:14.2 AS build

# Create the folder /app and work inside it.
WORKDIR /app
COPY bmi.c .

# Compile the code into a program called bmi.
RUN gcc -static -o bmi bmi.c -lm

FROM scratch
ARG VERSION=1.0
LABEL version="${VERSION}"
COPY --from=build /app/bmi /bmi

# Run as a non-root user (65534 = "nobody")
USER 65534:65534

# When the container starts, run /bmi.
# Any arguments you pass to docker run like 70 1.75 metric are handed to it.
ENTRYPOINT ["/bmi"]
