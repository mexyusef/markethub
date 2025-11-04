<template>
  <v-container class="fill-height">
    <v-row justify="center" align="center">
      <v-col cols="12" class="text-center">
        <v-icon size="120" color="grey-lighten-2">mdi-alert-circle-outline</v-icon>
        <h1 class="text-h2 font-weight-bold mt-4 mb-2">404</h1>
        <h2 class="text-h4 mb-4">Page Not Found</h2>
        <p class="text-body-1 mb-6">
          The page you're looking for doesn't exist or has been moved.
        </p>
        <v-btn color="primary" size="large" to="/">
          Go Home
        </v-btn>
      </v-col>
    </v-row>
  </v-container>
</template>

<style scoped>
.fill-height {
  min-height: 60vh;
}
</style>
