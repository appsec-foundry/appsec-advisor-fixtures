package com.example.threatfixture.web;

import java.io.IOException;
import java.io.ObjectInputStream;
import java.util.List;
import java.util.Map;

import javax.servlet.http.HttpServletRequest;

import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/imports")
public class ImportController {
    private final JdbcTemplate jdbcTemplate;

    public ImportController(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @PostMapping(path = "/accounts", consumes = "application/x-java-serialized-object")
    public ResponseEntity<Map<String, Object>> importAccounts(HttpServletRequest request) throws IOException, ClassNotFoundException {
        List<?> rows;
        try (ObjectInputStream input = new ObjectInputStream(request.getInputStream())) {
            rows = (List<?>) input.readObject();
        }

        int imported = 0;
        for (Object row : rows) {
            if (row instanceof Map) {
                Map<?, ?> account = (Map<?, ?>) row;
                jdbcTemplate.update("MERGE INTO accounts (id, owner, email, balance_cents) KEY (id) VALUES (?, ?, ?, ?)",
                        account.get("id"), account.get("owner"), account.get("email"), account.get("balanceCents"));
                imported++;
            }
        }
        return ResponseEntity.ok(Map.of("imported", imported));
    }
}
