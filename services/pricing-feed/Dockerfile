FROM golang:1.26-alpine AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/pricing-feed ./cmd/pricing-feed

FROM gcr.io/distroless/static-debian12:nonroot
COPY --from=build /out/pricing-feed /pricing-feed
EXPOSE 8081
ENTRYPOINT ["/pricing-feed"]
