<?php
// Sends our "page not found" page (404.html) with the right status. Why it's PHP: scripts/addresses.py.
http_response_code(404);
header("Content-Type: text/html; charset=utf-8");
readfile(__DIR__ . "/404.html");
