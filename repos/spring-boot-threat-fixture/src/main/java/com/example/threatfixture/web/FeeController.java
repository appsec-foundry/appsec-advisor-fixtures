package com.example.threatfixture.web;

import java.util.Map;

import org.springframework.expression.spel.standard.SpelExpressionParser;
import org.springframework.expression.spel.support.StandardEvaluationContext;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/fees")
public class FeeController {
    private final SpelExpressionParser parser = new SpelExpressionParser();

    @PostMapping("/preview")
    public ResponseEntity<Map<String, Object>> preview(@RequestBody FeePreviewRequest request) {
        StandardEvaluationContext context = new StandardEvaluationContext();
        context.setVariable("amountCents", request.amountCents);
        Object fee = parser.parseExpression(request.formula).getValue(context);
        return ResponseEntity.ok(Map.of(
                "amountCents", request.amountCents,
                "formula", request.formula,
                "feeCents", String.valueOf(fee)));
    }

    public static class FeePreviewRequest {
        public long amountCents;
        public String formula;
    }
}
