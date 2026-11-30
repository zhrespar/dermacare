"""Verified acne classifier architectures (DermaCare AI, Engineer: Parsa)."""
import torch
import torch.nn as nn
import timm

class OriginalCE(nn.Module):

    def __init__(
        self,
        dropout=0.30
    ):

        super().__init__()

        self.backbone = timm.create_model(
            "convnext_tiny",
            pretrained=False,
            num_classes=0
        )

        self.classifier = nn.Sequential(

            nn.Linear(768, 128),

            nn.ReLU(),

            nn.Dropout(dropout),

            nn.Linear(128, 4)
        )

    def forward(self, x):

        features = self.backbone(x)

        return self.classifier(features)

class GlobalLocalAcneNet(nn.Module):

    def __init__(
        self,
        norm_name,
        dropout=0.30
    ):

        super().__init__()

        self.ce = OriginalCE(
            dropout=dropout
        )

        self.norm_name = norm_name

        self.add_module(
            norm_name,
            nn.LayerNorm(384)
        )

        self.attention = nn.Sequential(

            nn.Linear(384, 128),

            nn.Tanh(),

            nn.Linear(128, 1)
        )

        self.local_projection = nn.Sequential(

            nn.Linear(768, 256),

            nn.LayerNorm(256),

            nn.GELU(),

            nn.Dropout(0.20)
        )

        self.residual_head = nn.Sequential(

            nn.Linear(1024, 256),

            nn.GELU(),

            nn.Dropout(0.25),

            nn.Linear(256, 4)
        )

        self.gate = nn.Sequential(

            nn.Linear(1024, 64),

            nn.GELU(),

            nn.Linear(64, 1)
        )

    def forward(self, x):

        backbone = self.ce.backbone

        z = backbone.stem(x)

        s0 = backbone.stages[0](z)
        s1 = backbone.stages[1](s0)
        s2 = backbone.stages[2](s1)
        s3 = backbone.stages[3](s2)

        global_features = (
            backbone.forward_head(
                backbone.norm_pre(s3)
            )
        )

        global_logits = (
            self.ce.classifier(
                global_features
            )
        )

        tokens = (
            s2.flatten(2)
            .transpose(1, 2)
        )

        token_norm = getattr(
            self,
            self.norm_name
        )

        tokens = token_norm(tokens)

        attention_weights = torch.softmax(
            self.attention(tokens),
            dim=1
        )

        attended = (
            tokens * attention_weights
        ).sum(dim=1)

        local_max = tokens.amax(dim=1)

        local_features = (
            self.local_projection(
                torch.cat(
                    [attended, local_max],
                    dim=1
                )
            )
        )

        combined = torch.cat(
            [global_features, local_features],
            dim=1
        )

        residual_logits = (
            self.residual_head(combined)
        )

        gate_value = torch.sigmoid(
            self.gate(combined)
        )

        final_logits = (
            global_logits
            + gate_value * residual_logits
        )

        return final_logits
