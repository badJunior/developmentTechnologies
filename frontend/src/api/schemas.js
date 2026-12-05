// ПОРОЖДЕННЫЙ ФАЙЛ. Не править руками.
export const schemas = {
  "definitions": {
    "User": {
      "type": "object",
      "required": [
        "id",
        "email",
        "name",
        "role"
      ],
      "properties": {
        "id": {
          "type": "string"
        },
        "email": {
          "type": "string"
        },
        "name": {
          "type": "string"
        },
        "role": {
          "type": "string"
        }
      }
    },
    "AuthResponse": {
      "type": "object",
      "required": [
        "access_token",
        "refresh_token",
        "token_type",
        "expires_in",
        "user"
      ],
      "properties": {
        "access_token": {
          "type": "string"
        },
        "refresh_token": {
          "type": "string"
        },
        "token_type": {
          "type": "string"
        },
        "expires_in": {
          "type": "number"
        },
        "user": {
          "$ref": "#/definitions/User"
        }
      }
    },
    "Booking": {
      "type": "object",
      "required": [
        "id",
        "seat_id",
        "user_id",
        "starts_at",
        "ends_at",
        "status"
      ],
      "properties": {
        "id": {
          "type": "string"
        },
        "seat_id": {
          "type": "string"
        },
        "user_id": {
          "type": "string"
        },
        "starts_at": {
          "type": "string",
          "format": "date-time"
        },
        "ends_at": {
          "type": "string",
          "format": "date-time"
        },
        "status": {
          "type": "string"
        }
      }
    },
    "BusyInterval": {
      "type": "object",
      "required": [
        "starts_at",
        "ends_at"
      ],
      "properties": {
        "starts_at": {
          "type": "string",
          "format": "date-time"
        },
        "ends_at": {
          "type": "string",
          "format": "date-time"
        }
      }
    },
    "Seat": {
      "type": "object",
      "required": [
        "id",
        "code",
        "kind",
        "capacity",
        "is_available",
        "is_fully_booked",
        "busy_intervals"
      ],
      "properties": {
        "id": {
          "type": "string"
        },
        "code": {
          "type": "string"
        },
        "kind": {
          "type": "string"
        },
        "capacity": {
          "type": "number"
        },
        "is_available": {
          "type": "boolean"
        },
        "is_fully_booked": {
          "type": "boolean"
        },
        "busy_intervals": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/BusyInterval"
          }
        }
      }
    },
    "SeatListResponse": {
      "type": "object",
      "required": [
        "items"
      ],
      "properties": {
        "items": {
          "type": "array",
          "items": {
            "$ref": "#/definitions/Seat"
          }
        }
      }
    },
    "TokenPair": {
      "type": "object",
      "required": [
        "access_token",
        "refresh_token",
        "expires_in"
      ],
      "properties": {
        "access_token": {
          "type": "string"
        },
        "refresh_token": {
          "type": "string"
        },
        "expires_in": {
          "type": "number"
        }
      }
    }
  },
  "User": {
    "type": "object",
    "required": [
      "id",
      "email",
      "name",
      "role"
    ],
    "properties": {
      "id": {
        "type": "string"
      },
      "email": {
        "type": "string"
      },
      "name": {
        "type": "string"
      },
      "role": {
        "type": "string"
      }
    }
  },
  "AuthResponse": {
    "type": "object",
    "required": [
      "access_token",
      "refresh_token",
      "token_type",
      "expires_in",
      "user"
    ],
    "properties": {
      "access_token": {
        "type": "string"
      },
      "refresh_token": {
        "type": "string"
      },
      "token_type": {
        "type": "string"
      },
      "expires_in": {
        "type": "number"
      },
      "user": {
        "$ref": "#/definitions/User"
      }
    }
  },
  "Booking": {
    "type": "object",
    "required": [
      "id",
      "seat_id",
      "user_id",
      "starts_at",
      "ends_at",
      "status"
    ],
    "properties": {
      "id": {
        "type": "string"
      },
      "seat_id": {
        "type": "string"
      },
      "user_id": {
        "type": "string"
      },
      "starts_at": {
        "type": "string",
        "format": "date-time"
      },
      "ends_at": {
        "type": "string",
        "format": "date-time"
      },
      "status": {
        "type": "string"
      }
    }
  },
  "BusyInterval": {
    "type": "object",
    "required": [
      "starts_at",
      "ends_at"
    ],
    "properties": {
      "starts_at": {
        "type": "string",
        "format": "date-time"
      },
      "ends_at": {
        "type": "string",
        "format": "date-time"
      }
    }
  },
  "Seat": {
    "type": "object",
    "required": [
      "id",
      "code",
      "kind",
      "capacity",
      "is_available",
      "is_fully_booked",
      "busy_intervals"
    ],
    "properties": {
      "id": {
        "type": "string"
      },
      "code": {
        "type": "string"
      },
      "kind": {
        "type": "string"
      },
      "capacity": {
        "type": "number"
      },
      "is_available": {
        "type": "boolean"
      },
      "is_fully_booked": {
        "type": "boolean"
      },
      "busy_intervals": {
        "type": "array",
        "items": {
          "$ref": "#/definitions/BusyInterval"
        }
      }
    }
  },
  "SeatListResponse": {
    "type": "object",
    "required": [
      "items"
    ],
    "properties": {
      "items": {
        "type": "array",
        "items": {
          "$ref": "#/definitions/Seat"
        }
      }
    }
  },
  "TokenPair": {
    "type": "object",
    "required": [
      "access_token",
      "refresh_token",
      "expires_in"
    ],
    "properties": {
      "access_token": {
        "type": "string"
      },
      "refresh_token": {
        "type": "string"
      },
      "expires_in": {
        "type": "number"
      }
    }
  }
};
