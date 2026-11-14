<?php

use Illuminate\Support\Facades\Route;

Route::get('/', function () {
    return view('welcome');
});

Route::get('/metrics', function () {
    $booksCount = \App\Models\Book::count();
    $usersCount = \App\Models\User::count();
    $requests = (int) \Illuminate\Support\Facades\Cache::get('app_requests_total', 0) + 1;
    \Illuminate\Support\Facades\Cache::put('app_requests_total', $requests, 86400);
    return response(
        "# HELP http_requests_total Total HTTP requests processed\n" .
        "# TYPE http_requests_total counter\n" .
        "http_requests_total{handler=\"laravel\",method=\"GET\",status=\"200\"} {$requests}\n" .
        "# HELP app_books_total Total books in catalog\n" .
        "# TYPE app_books_total gauge\n" .
        "app_books_total {$booksCount}\n" .
        "# HELP app_users_total Total registered users\n" .
        "# TYPE app_users_total gauge\n" .
        "app_users_total {$usersCount}\n",
        200,
        ['Content-Type' => 'text/plain; version=0.0.4; charset=utf-8']
    );
});
